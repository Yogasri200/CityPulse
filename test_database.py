import psycopg2

try:
    connection = psycopg2.connect(
        host="localhost",
        port="5432",
        database="citypulse",
        user="postgres",
        password="suba2006"
    )

    print("✅ PostgreSQL connection successful!")

    connection.close()

except Exception as e:
    print("❌ Connection failed!")
    print(e)