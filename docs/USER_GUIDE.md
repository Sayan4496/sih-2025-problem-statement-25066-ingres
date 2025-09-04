# INGRES Groundwater ChatBOT - User Guide

Welcome to the INGRES Groundwater ChatBOT! This guide will help you get started with using the AI-powered groundwater data analysis system.

## 🎯 Getting Started

### Accessing the System
1. Open your web browser
2. Navigate to: `http://localhost:3000` (or your deployed URL)
3. You'll see the main chat interface

### First Steps
1. **Choose Your Language**: Use the language selector in the top-right corner
2. **Start Chatting**: Type your question in the input box
3. **View Results**: See responses and visualizations in the right panel

## 💬 How to Use the Chatbot

### Basic Queries

#### Data Queries
Ask about specific groundwater data:
- "Show groundwater levels in Punjab"
- "What is the water quality in Maharashtra?"
- "Display stations in Karnataka"

#### Time-based Queries
Include time periods in your questions:
- "Show groundwater levels in 2023"
- "Compare data from 2022 and 2023"
- "What are the recent trends?"

#### Location-based Queries
Specify locations for targeted results:
- "Groundwater data for Delhi"
- "Show stations in Rajasthan"
- "Water quality in Tamil Nadu"

### Advanced Queries

#### Analysis Requests
Ask for data analysis:
- "Analyze groundwater trends in Gujarat"
- "What are the quality patterns?"
- "Show correlation between parameters"

#### Comparison Queries
Compare different datasets:
- "Compare recharge vs extraction"
- "Which state has better water quality?"
- "Show before and after monsoon data"

#### Visualization Requests
Request specific chart types:
- "Show a map of stations"
- "Create a chart of water levels"
- "Display a heatmap of quality data"

## 🌐 Multilingual Support

### Supported Languages
The chatbot supports 10 languages:

| Language | Code | Example Query |
|----------|------|---------------|
| English | en | "Show groundwater data in Punjab" |
| Hindi | hi | "पंजाब में भूजल डेटा दिखाएं" |
| Bengali | bn | "পাঞ্জাবে ভূগর্ভস্থ জল ডেটা দেখান" |
| Telugu | te | "పంజాబ్‌లో భూగర్భజల డేటా చూపించండి" |
| Marathi | mr | "पंजाबमध्ये भूजल डेटा दाखवा" |
| Tamil | ta | "பஞ்சாபில் நிலத்தடி நீர் தரவைக் காட்டுங்கள்" |
| Gujarati | gu | "પંજાબમાં ભૂગર્ભજળ ડેટા બતાવો" |
| Kannada | kn | "ಪಂಜಾಬ್ನಲ್ಲಿ ಭೂಗರ್ಭಜಲ ಡೇಟಾವನ್ನು ತೋರಿಸಿ" |
| Odia | or | "ପଞ୍ଜାବରେ ଭୂଗର୍ଭଜଳ ତଥ୍ୟ ଦେଖାନ୍ତୁ" |
| Punjabi | pa | "ਪੰਜਾਬ ਵਿੱਚ ਭੂਜਲ ਡੇਟਾ ਦਿਖਾਓ" |

### Language Switching
1. Click the language selector in the top-right corner
2. Choose your preferred language
3. Continue chatting in the selected language

## 📊 Understanding Visualizations

### Chart Types

#### Line Charts
- **Purpose**: Show trends over time
- **Example**: "Show water level trends in 2023"
- **Data**: Time series data with continuous values

#### Bar Charts
- **Purpose**: Compare different categories
- **Example**: "Compare water quality across states"
- **Data**: Categorical data with numerical values

#### Maps
- **Purpose**: Show geographical distribution
- **Example**: "Show groundwater stations on map"
- **Data**: Location data with coordinates

#### Heatmaps
- **Purpose**: Show parameter correlations
- **Example**: "Show quality parameter heatmap"
- **Data**: Matrix data with color-coded values

#### Tables
- **Purpose**: Display detailed data
- **Example**: "Show detailed measurements"
- **Data**: Structured tabular data

### Interacting with Visualizations
- **Zoom**: Use mouse wheel or zoom controls
- **Pan**: Click and drag to move around
- **Hover**: Hover over data points for details
- **Click**: Click on elements for more information

## 🔍 Data Interpretation

### Water Quality Parameters

#### pH (Potential of Hydrogen)
- **Range**: 0-14 (7 is neutral)
- **Good**: 6.5-8.5
- **Interpretation**: 
  - < 6.5: Acidic (may cause corrosion)
  - > 8.5: Alkaline (may cause scaling)

#### TDS (Total Dissolved Solids)
- **Unit**: mg/L
- **Good**: < 500 mg/L
- **Interpretation**:
  - < 500: Excellent
  - 500-1000: Good
  - 1000-2000: Fair
  - > 2000: Poor

#### Chloride
- **Unit**: mg/L
- **Good**: < 250 mg/L
- **Interpretation**: High levels indicate saltwater intrusion

#### Fluoride
- **Unit**: mg/L
- **Good**: 0.5-1.5 mg/L
- **Interpretation**: 
  - < 0.5: Dental caries risk
  - > 1.5: Dental fluorosis risk

#### Nitrate
- **Unit**: mg/L
- **Good**: < 45 mg/L
- **Interpretation**: High levels indicate pollution

#### Arsenic
- **Unit**: mg/L
- **Good**: < 0.01 mg/L
- **Interpretation**: Toxic, causes health issues

### Water Level Interpretation

#### Depth to Water Level
- **Unit**: meters below ground level
- **Shallow**: < 5m (good accessibility)
- **Moderate**: 5-15m (acceptable)
- **Deep**: > 15m (requires deeper wells)

#### Seasonal Variations
- **Pre-monsoon**: Usually deeper (March-May)
- **Post-monsoon**: Usually shallower (October-December)
- **Trends**: Declining levels indicate over-extraction

## 🎯 Sample Queries by Category

### State-wise Data
```
"Show groundwater data for Punjab"
"Compare water quality in Maharashtra and Karnataka"
"Which districts in Rajasthan have the best water quality?"
```

### Time-based Analysis
```
"Show groundwater trends from 2020 to 2023"
"Compare pre-monsoon and post-monsoon levels"
"What are the seasonal variations in Delhi?"
```

### Quality Analysis
```
"Show pH levels across all stations"
"Which areas have high arsenic content?"
"Display TDS distribution in Gujarat"
```

### Recharge and Extraction
```
"Show recharge data for 2023"
"Compare extraction vs recharge in Haryana"
"Which states have sustainable groundwater use?"
```

### Station Information
```
"Show all monitoring stations in Tamil Nadu"
"Display station details for GW001"
"Which stations have the most recent data?"
```

## 🔧 Tips for Better Results

### Be Specific
- **Good**: "Show groundwater levels in Punjab for 2023"
- **Better**: "Show average groundwater levels in Punjab districts for 2023"

### Use Clear Language
- **Good**: "water data"
- **Better**: "groundwater quality data"

### Include Context
- **Good**: "Show trends"
- **Better**: "Show groundwater level trends in Maharashtra from 2020 to 2023"

### Ask Follow-up Questions
- "Can you show this data on a map?"
- "What does this trend indicate?"
- "Compare this with other states"

## 🚨 Understanding Alerts and Warnings

### Data Quality Indicators
- **Verified**: Data has been validated
- **Unverified**: Data needs validation
- **Good**: High confidence in measurements
- **Fair**: Moderate confidence
- **Poor**: Low confidence or potential issues

### Sustainability Indicators
- **Sustainable**: Recharge > Extraction
- **Over-extracted**: Extraction > Recharge
- **Critical**: Severe over-extraction

### Quality Warnings
- **High TDS**: Water may be brackish
- **High Nitrate**: Potential pollution
- **High Arsenic**: Health risk
- **Low pH**: Corrosive water

## 📱 Mobile Usage

### Responsive Design
The interface adapts to mobile devices:
- Touch-friendly controls
- Swipe gestures for navigation
- Optimized layouts for small screens

### Mobile Tips
- Use landscape mode for better chart viewing
- Pinch to zoom on maps
- Tap and hold for detailed information

## 🆘 Getting Help

### Built-in Help
- Type "help" for available commands
- Use "examples" for sample queries
- Ask "what can you do?" for capabilities

### Common Issues
1. **No Results**: Try broader search terms
2. **Slow Response**: Check your internet connection
3. **Visualization Issues**: Refresh the page

### Support
- Check the FAQ section
- Contact system administrators
- Report issues through the feedback form

## 📚 Advanced Features

### Data Export
- Download charts as images
- Export data as CSV
- Save reports as PDF

### Custom Dashboards
- Create personalized views
- Save favorite queries
- Set up alerts for data changes

### API Access
- Programmatic access to data
- Integration with other systems
- Custom applications

## 🎓 Learning Resources

### Tutorial Videos
- Basic usage tutorial
- Advanced query techniques
- Data interpretation guide

### Documentation
- Technical specifications
- Data dictionary
- API documentation

### Training Materials
- User manual
- Best practices guide
- Case studies

---

**Happy Analyzing!** The INGRES Groundwater ChatBOT is here to help you understand and analyze groundwater data effectively. Start with simple queries and gradually explore more complex analyses.
