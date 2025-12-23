 
import requests
import os

def get_stock_data(company_name, interval):
    """
    Fetch intraday stock data from Alpha Vantage API and store in MySQL database
    
    Args:
        company_name: Stock symbol (e.g., 'IBM', 'AAPL')
        interval: Time interval in minutes (1, 5, 15, 30, 60)
    """
    # Get API key from environment variable or use provided key
    api_key = os.getenv('ALPHA_VANTAGE_API_KEY', 'S5EH3VNQ0WZ5KR74')
    
    # Request data from Alpha Vantage API
    url = f"https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&symbol={company_name}&interval={interval}min&apikey={api_key}"
    response = requests.get(url)
    print(f"API Response Status: {response.status_code}")
    
    import json
    # Load the JSON data
    data = response.json()
    
    # Connect to MySQL
    import mysql.connector

    # Get database credentials from environment or use defaults
    db_host = os.getenv('DB_HOST', 'localhost')
    db_user = os.getenv('DB_USER', 'root')
    db_password = os.getenv('DB_PASSWORD', '')
    
    connection = mysql.connector.connect(
        host=db_host,
        user=db_user,
        password=db_password
    )
 
    cursor = connection.cursor()
    # Create the database if it doesn't exist
    cursor.execute("CREATE DATABASE IF NOT EXISTS stockcompany")
    # Switch to the newly created database
    cursor.execute("USE stockcompany")
    
    # Extract company symbol from API response
    company_symbol = data['Meta Data']['2. Symbol']

    # Create a table to store the stock data with improved schema
    create_table_query = f"""
    CREATE TABLE IF NOT EXISTS {company_symbol} (
        timestamp DATETIME PRIMARY KEY,
        open_price DECIMAL(10, 4),
        high_price DECIMAL(10, 4),
        low_price DECIMAL(10, 4),
        close_price DECIMAL(10, 4),
        volume BIGINT
    )
    """
    cursor.execute(create_table_query)

    # Iterate through the data and insert it into the table
    time_series_key = f"Time Series ({str(interval)}min)"
    for timestamp, values in data[time_series_key].items():
        open_price = values["1. open"]
        high_price = values["2. high"]
        low_price = values["3. low"]
        close_price = values["4. close"]
        volume = values["5. volume"]

        insert_query = f"""
        INSERT INTO {company_symbol} (timestamp, open_price, high_price, low_price, close_price, volume)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            open_price = VALUES(open_price),
            high_price = VALUES(high_price),
            low_price = VALUES(low_price),
            close_price = VALUES(close_price),
            volume = VALUES(volume)
        """
        cursor.execute(insert_query, (timestamp, open_price, high_price, low_price, close_price, volume))

    # Commit the changes to the database
    connection.commit()
    print(f"Successfully inserted {cursor.rowcount} records for {company_symbol}")

    # Close the cursor and connection
    cursor.close()
    connection.close()
    
    return data

# Main execution
if __name__ == "__main__":
    # Get user input for company symbol and time interval
    company = str(input("Enter company symbol (e.g., IBM, AAPL): ")).upper()
    time_interval = str(input("Enter time interval (1, 5, 15, 30, 60): "))
    
    # Fetch and store data
    result_data = get_stock_data(company, time_interval)
    print(f"\nData successfully fetched and stored for {company}")
    print(f"Time interval: {time_interval} minutes")
