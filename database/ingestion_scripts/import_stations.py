#!/usr/bin/env python3
"""
Groundwater stations data import script
Imports station data from CSV/Excel files into PostgreSQL database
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
        logging.FileHandler('logs/import_stations.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

class StationImporter:
    """Import groundwater stations data"""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = create_engine(database_url)
        
    def import_from_csv(self, file_path: str, batch_size: int = 1000) -> dict:
        """
        Import stations from CSV file
        """
        try:
            logging.info(f"Starting import from CSV: {file_path}")
            
            # Read CSV file
            df = pd.read_csv(file_path)
            
            # Validate required columns
            required_columns = ['station_id', 'name', 'state', 'district', 'latitude', 'longitude']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                raise ValueError(f"Missing required columns: {missing_columns}")
            
            # Clean and validate data
            df = self._clean_station_data(df)
            
            # Import in batches
            total_records = len(df)
            imported_count = 0
            failed_count = 0
            
            for i in range(0, total_records, batch_size):
                batch = df.iloc[i:i + batch_size]
                
                try:
                    # Insert batch
                    batch.to_sql(
                        'groundwater_stations_temp',
                        self.engine,
                        if_exists='replace',
                        index=False,
                        method='multi'
                    )
                    
                    # Insert into main table with conflict resolution
                    with self.engine.connect() as conn:
                        conn.execute("""
                            INSERT INTO groundwater_stations (
                                station_id, name, state, district, block, village,
                                latitude, longitude, elevation, station_type, is_active
                            )
                            SELECT 
                                station_id, name, state, district, block, village,
                                latitude, longitude, elevation, station_type, is_active
                            FROM groundwater_stations_temp
                            ON CONFLICT (station_id) DO UPDATE SET
                                name = EXCLUDED.name,
                                state = EXCLUDED.state,
                                district = EXCLUDED.district,
                                block = EXCLUDED.block,
                                village = EXCLUDED.village,
                                latitude = EXCLUDED.latitude,
                                longitude = EXCLUDED.longitude,
                                elevation = EXCLUDED.elevation,
                                station_type = EXCLUDED.station_type,
                                is_active = EXCLUDED.is_active,
                                updated_at = CURRENT_TIMESTAMP
                        """)
                        
                        # Update location geometry
                        conn.execute("""
                            UPDATE groundwater_stations 
                            SET location = ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)
                            WHERE station_id IN (
                                SELECT station_id FROM groundwater_stations_temp
                            )
                        """)
                        
                        conn.commit()
                    
                    # Drop temp table
                    with self.engine.connect() as conn:
                        conn.execute("DROP TABLE IF EXISTS groundwater_stations_temp")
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
    
    def import_from_excel(self, file_path: str, sheet_name: str = 'Stations', batch_size: int = 1000) -> dict:
        """
        Import stations from Excel file
        """
        try:
            logging.info(f"Starting import from Excel: {file_path}, sheet: {sheet_name}")
            
            # Read Excel file
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            
            # Use same logic as CSV import
            return self.import_from_csv_dataframe(df, batch_size)
            
        except Exception as e:
            logging.error(f"Excel import failed: {str(e)}")
            raise
    
    def _clean_station_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and validate station data
        """
        # Remove duplicates based on station_id
        df = df.drop_duplicates(subset=['station_id'], keep='last')
        
        # Fill missing values
        df['block'] = df['block'].fillna('')
        df['village'] = df['village'].fillna('')
        df['elevation'] = pd.to_numeric(df['elevation'], errors='coerce').fillna(0)
        df['station_type'] = df['station_type'].fillna('observation')
        df['is_active'] = df.get('is_active', True)
        
        # Validate coordinates
        df = df[
            (df['latitude'] >= -90) & (df['latitude'] <= 90) &
            (df['longitude'] >= -180) & (df['longitude'] <= 180)
        ]
        
        # Clean text fields
        text_columns = ['name', 'state', 'district', 'block', 'village', 'station_type']
        for col in text_columns:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()
        
        return df
    
    def _import_from_csv_dataframe(self, df: pd.DataFrame, batch_size: int) -> dict:
        """
        Import from DataFrame (used by both CSV and Excel methods)
        """
        # Validate required columns
        required_columns = ['station_id', 'name', 'state', 'district', 'latitude', 'longitude']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        # Clean and validate data
        df = self._clean_station_data(df)
        
        # Import in batches
        total_records = len(df)
        imported_count = 0
        failed_count = 0
        
        for i in range(0, total_records, batch_size):
            batch = df.iloc[i:i + batch_size]
            
            try:
                # Insert batch
                batch.to_sql(
                    'groundwater_stations_temp',
                    self.engine,
                    if_exists='replace',
                    index=False,
                    method='multi'
                )
                
                # Insert into main table with conflict resolution
                with self.engine.connect() as conn:
                    conn.execute("""
                        INSERT INTO groundwater_stations (
                            station_id, name, state, district, block, village,
                            latitude, longitude, elevation, station_type, is_active
                        )
                        SELECT 
                            station_id, name, state, district, block, village,
                            latitude, longitude, elevation, station_type, is_active
                        FROM groundwater_stations_temp
                        ON CONFLICT (station_id) DO UPDATE SET
                            name = EXCLUDED.name,
                            state = EXCLUDED.state,
                            district = EXCLUDED.district,
                            block = EXCLUDED.block,
                            village = EXCLUDED.village,
                            latitude = EXCLUDED.latitude,
                            longitude = EXCLUDED.longitude,
                            elevation = EXCLUDED.elevation,
                            station_type = EXCLUDED.station_type,
                            is_active = EXCLUDED.is_active,
                            updated_at = CURRENT_TIMESTAMP
                    """)
                    
                    # Update location geometry
                    conn.execute("""
                        UPDATE groundwater_stations 
                        SET location = ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)
                        WHERE station_id IN (
                            SELECT station_id FROM groundwater_stations_temp
                        )
                    """)
                    
                    conn.commit()
                
                # Drop temp table
                with self.engine.connect() as conn:
                    conn.execute("DROP TABLE IF EXISTS groundwater_stations_temp")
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
    parser = argparse.ArgumentParser(description='Import groundwater stations data')
    parser.add_argument('file_path', help='Path to CSV or Excel file')
    parser.add_argument('--database-url', required=True, help='Database connection URL')
    parser.add_argument('--batch-size', type=int, default=1000, help='Batch size for import')
    parser.add_argument('--sheet-name', default='Stations', help='Excel sheet name')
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
    importer = StationImporter(args.database_url)
    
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
