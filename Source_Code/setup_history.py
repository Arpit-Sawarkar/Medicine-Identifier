from database import get_db_connection
connection = get_db_connection()
cursor = connection.cursor()
cursor.execute("""
    ALTER TABLE search_history
    ADD COLUMN search_type VARCHAR(10) NOT NULL DEFAULT 'Search'""")
cursor.execute("""
    CREATE TABLE IF NOT EXISTS ai_history (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        question TEXT,
        answer TEXT,
        asked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
connection.commit()
connection.close()
print("History tables ready")