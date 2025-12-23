# Stock Market Intraday Data Collection System

## 📈 Project Overview
A Python-based system for collecting real-time intraday stock market data using the Alpha Vantage API and storing it efficiently in a MySQL database for further analysis.

## 🎯 Features
- **Real-time Data Fetching**: Collect intraday stock data at various intervals
- **API Integration**: Alpha Vantage API for reliable stock data
- **Database Storage**: Automated MySQL database management
- **Flexible Intervals**: Support for 1, 5, 15, 30, and 60-minute intervals
- **Duplicate Handling**: ON DUPLICATE KEY UPDATE for data integrity
- **Environment Configuration**: Secure credential management

## 🛠️ Technologies
- **Language**: Python 3.x
- **Database**: MySQL
- **API**: Alpha Vantage (Stock Market Data)
- **Libraries**: requests, mysql-connector-python

## 🔧 Configuration

### Environment Variables
Create a `.env` file:
```env
ALPHA_VANTAGE_API_KEY=your_api_key_here
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
```

### Database Setup
The script automatically:
- Creates database `stockcompany` if not exists
- Creates tables for each stock symbol
- Handles schema migration

## 📊 Database Schema
```sql
CREATE TABLE {symbol} (
    timestamp DATETIME PRIMARY KEY,
    open_price DECIMAL(10, 4),
    high_price DECIMAL(10, 4),
    low_price DECIMAL(10, 4),
    close_price DECIMAL(10, 4),
    volume BIGINT
)
```

## 🚀 Usage

### Basic Usage
```bash
python jsondatastoreinmysqldatabase.py
```

### Interactive Prompts
```
Enter company symbol (e.g., IBM, AAPL): AAPL
Enter time interval (1, 5, 15, 30, 60): 5
```

## 📁 Project Files
```
├── jsondatastoreinmysqldatabase.py  # Main data collection script
├── main.ipynb                       # Jupyter notebook for exploration
└── README.md                        # Documentation
```

## 💡 Key Features Explained

### 1. API Integration
- Fetches data from Alpha Vantage
- Handles API rate limits
- Error handling for failed requests

### 2. Data Processing
- Parses JSON responses
- Validates data integrity
- Formats timestamps correctly

### 3. Database Management
- Auto-creates databases and tables
- Prevents duplicate entries
- Updates existing records when necessary

## 📈 Supported Stock Symbols
Any valid stock symbol from major exchanges:
- NYSE (New York Stock Exchange)
- NASDAQ
- And more...

## ⚙️ Advanced Configuration

### Custom Database Connection
```python
get_stock_data(
    company_name="TSLA",
    interval=15
)
```

### Batch Processing
Modify the script to process multiple symbols in a loop.

## 🔒 Security Best Practices
- Never commit API keys to version control
- Use environment variables for credentials
- Implement rate limiting for API calls
- Secure database credentials

## 🐛 Troubleshooting

### Common Issues
1. **API Rate Limit**: Free tier allows 5 requests/minute
2. **Database Connection**: Check MySQL service is running
3. **Invalid Symbol**: Verify stock symbol exists

## 📊 Data Analysis
Use the stored data for:
- Technical analysis
- Price prediction models
- Portfolio optimization
- Market trend analysis

## 🔄 Future Enhancements
- [ ] Add data validation layers
- [ ] Implement logging system
- [ ] Create data visualization dashboard
- [ ] Add support for multiple data providers
- [ ] Automated scheduled data collection

## 👨‍💻 Development
This project demonstrates:
- API integration skills
- Database design and management
- Data pipeline development
- Error handling and validation

## 📝 License
MIT License

---
**Note**: Ensure you comply with Alpha Vantage's terms of service and API usage limits.
