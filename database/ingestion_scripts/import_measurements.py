#!/usr/bin/env python3
"""
Groundwater measurements data import script
Imports measurement data from CSV/Excel files into PostgreSQL database
"""

import pandas as pd
import psycopg2
from sqlalchemy import create_engine
import logging
import argparse
import os
from datetime import datetime
import sys

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/import_measurements.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

class MeasurementImporter:
    """Import groundwater measurements data"""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = create_engine(database_url)
        
    def import_from_csv(self, file_path: str, batch_size: int = 1000) -> dict:
        """
        Import measurements from CSV file
        """
        try:
            logging.info(f"Starting import from CSV: {file_path}")
            
            # Read CSV file
            df = pd.read_csv(file_path)
            
            # Validate required columns
            required_columns = ['station_id', 'measurement_date']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                raise ValueError(f"Missing required columns: {missing_columns}")
            
            # Clean and validate data
            df = self._clean_measurement_data(df)
            
            # Import in batches
            total_records = len(df)
            imported_count = 0
            failed_count = 0
            
            for i in range(0, total_records, batch_size):
                batch = df.iloc[i:i + batch_size]
                
                try:
                    # Insert batch
                    batch.to_sql(
                        'groundwater_measurements_temp',
                        self.engine,
                        if_exists='replace',
                        index=False,
                        method='multi'
                    )
                    
                    # Insert into main table
                    with self.engine.connect() as conn:
                        conn.execute("""
                            INSERT INTO groundwater_measurements (
                                station_id, measurement_date, water_level, water_level_quality,
                                ph, electrical_conductivity, total_dissolved_solids,
                                chloride, fluoride, nitrate, arsenic, iron,
                                temperature, turbidity, data_source, data_quality, remarks
                            )
                            SELECT 
                                gs.id as station_id,
                                measurement_date, water_level, water_level_quality,
                                ph, electrical_conductivity, total_dissolved_solids,
                                chloride, fluoride, nitrate, arsenic, iron,
                                temperature, turbidity, data_source, data_quality, remarks
                            FROM groundwater_measurements_temp gmt
                            JOIN groundwater_stations gs ON gs.station_id = gmt.station_id
                            WHERE NOT EXISTS (
                                SELECT 1 FROM groundwater_measurements gm
                                WHERE gm.station_id = gs.id 
                                AND gm.measurement_date = gmt.measurement_date
                            )
                        """)
                        
                        conn.commit()
                    
                    # Drop temp table
                    with self.engine.connect() as conn:
                        conn.execute("DROP TABLE IF EXISTS groundwater_measurements_temp")
                        conn.commit()
                    
                    imported_count += len(batch)
                    logging.info(f"Imported batch {i//batch_size + 1}: {len(batch)} records")
                    
                except Exception as e:
                    failed_count += len(batch)
                    logging.error(f"Failed to import batch {i//batch_size + 1}: {str(e)}")
            
            result = {
                'total_records': total_records,
                'imported_count': imported_count,
                'failed_count': failed_count,
                'success_rate': (imported_count / total_records * 100) if total_records > 0 else 0
            }
            
            logging.info(f"Import completed: {result}")
            return result
            
        except Exception as e:
            logging.error(f"Import failed: {str(e)}")
            raise
    
    def import_from_excel(self, file_path: str, sheet_name: str = 'Measurements', batch_size: int = 1000) -> dict:
        """
        Import measurements from Excel file
        """
        try:
            logging.info(f"Starting import from Excel: {file_path}, sheet: {sheet_name}")
            
            # Read Excel file
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            
            # Use same logic as CSV import
            return self._import_from_dataframe(df, batch_size)
            
        except Exception as e:
            logging.error(f"Excel import failed: {str(e)}")
            raise
    
    def _clean_measurement_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and validate measurement data
        """
        # Convert measurement_date to datetime
        df['measurement_date'] = pd.to_datetime(df['measurement_date'], errors='coerce')
        
        # Remove rows with invalid dates
        df = df.dropna(subset=['measurement_date'])
        
        # Fill missing values for optional columns
        optional_columns = [
            'water_level', 'water_level_quality', 'ph', 'electrical_conductivity',
            'total_dissolved_solids', 'chloride', 'fluoride', 'nitrate', 'arsenic',
            'iron', 'temperature', 'turbidity', 'data_source', 'data_quality', 'remarks'
        ]
        
        for col in optional_columns:
            if col in df.columns:
                if col in ['water_level', 'ph', 'electrical_conductivity', 'total_dissolved_solids',
                          'chloride', 'fluoride', 'nitrate', 'arsenic', 'iron', 'temperature', 'turbidity']:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                else:
                    df[col] = df[col].fillna('')
        
        # Validate water level quality
        if 'water_level_quality' in df.columns:
            valid_qualities = ['good', 'fair', 'poor']
            df['water_level_quality'] = df['water_level_quality'].apply(
                lambda x: x if x in valid_qualities else 'good'
            )
        
        # Validate data quality
        if 'data_quality' in df.columns:
            valid_qualities = ['verified', 'unverified']
            df['data_quality'] = df['data_quality'].apply(
                lambda x: x if x in valid_qualities else 'unverified'
            )
        
        # Clean text fields
        text_columns = ['water_level_quality', 'data_source', 'data_quality', 'remarks']
        for col in text_columns:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()
        
        return df
    
    def _import_from_dataframe(self, df: pd.DataFrame, batch_size: int) -> dict:
        """
        Import from DataFrame (used by both CSV and Excel methods)
        """
        # Validate required columns
        required_columns = ['station_id', 'measurement_date']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        # Clean and validate data
        df = self._clean_measurement_data(df)
        
        # Import in batches
        total_records = len(df)
        imported_count = 0
        failed_count = 0
        
        for i in range(0, total_records, batch_size):
            batch = df.iloc[i:i + batch_size]
            
            try:
                # Insert batch
                batch.to_sql(
                    'groundwater_measurements_temp',
                    self.engine,
                    if_exists='replace',
                    index=False,
                    method='multi'
                )
                
                # Insert into main table
                with self.engine.connect() as conn:
                    conn.execute("""
                        INSERT INTO groundwater_measurements (
                            station_id, measurement_date, water_level, water_level_quality,
                            ph, electrical_conductivity, total_dissolved_solids,
                            chloride, fluoride, nitrate, arsenic, iron,
                            temperature, turbidity, data_source, data_quality, remarks
                        )
                        SELECT 
                            gs.id as station_id,
                            measurement_date, water_level, water_level_quality,
                            ph, electrical_conductivity, total_dissolved_solids,
                            chloride, fluoride, nitrate, arsenic, iron,
                            temperature, turbidity, data_source, data_quality, remarks
                        FROM groundwater_measurements_temp gmt
                        JOIN groundwater_stations gs ON gs.station_id = gmt.station_id
                        WHERE NOT EXISTS (
                            SELECT 1 FROM groundwater_measurements gm
                            WHERE gm.station_id = gs.id 
                            AND gm.measurement_date = gmt.measurement_date
                        )
                    """)
                    
                    conn.commit()
                
                # Drop temp table
                with self.engine.connect() as conn:
                    conn.execute("DROP TABLE IF EXISTS groundwater_measurements_temp")
                    conn.commit()
                
                imported_count += len(batch)
                logging.info(f"Imported batch {i//batch_size + 1}: {len(batch)} records")
                
            except Exception as e:
                failed_count += len(batch)
                logging.error(f"Failed to import batch {i//batch_size + 1}: {str(e)}")
        
        result = {
            'total_records': total_records,
            'imported_count': imported_count,
            'failed_count': failed_count,
            'success_rate': (imported_count / total_records * 100) if total_records > 0 else 0
        }
        
        logging.info(f"Import completed: {result}")
        return result

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Import groundwater measurements data')
    parser.add_argument('file_path', help='Path to CSV or Excel file')
    parser.add_argument('--database-url', required=True, help='Database connection URL')
    parser.add_argument('--batch-size', type=int, default=1000, help='Batch size for import')
    parser.add_argument('--sheet-name', default='Measurements', help='Excel sheet name')
    parser.add_argument('--file-type', choices=['csv', 'excel'], help='File type (auto-detected if not specified)')
    
    args = parser.parse_args()
    
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    # Determine file type
    if not args.file_type:
        if args.file_path.lower().endswith('.csv'):
            args.file_type = 'csv'
        elif args.file_path.lower().endswith(('.xlsx', '.xls')):
            args.file_type = 'excel'
        else:
            raise ValueError("Could not determine file type. Please specify --file-type")
    
    # Initialize importer
    importer = MeasurementImporter(args.database_url)
    
    try:
        if args.file_type == 'csv':
            result = importer.import_from_csv(args.file_path, args.batch_size)
        else:
            result = importer.import_from_excel(args.file_path, args.sheet_name, args.batch_size)
        
        print(f"Import completed successfully!")
        print(f"Total records: {result['total_records']}")
        print(f"Imported: {result['imported_count']}")
        print(f"Failed: {result['failed_count']}")
        print(f"Success rate: {result['success_rate']:.2f}%")
        
    except Exception as e:
        logging.error(f"Import failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
