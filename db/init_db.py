import sqlite3
import os
from datetime import datetime

# Database schema SQL
CREATE_PRESETS_TABLE = """
CREATE TABLE IF NOT EXISTS presets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    prompt TEXT NOT NULL,
    style_preset TEXT NOT NULL,
    scale REAL DEFAULT 1.0,
    roof_slope REAL DEFAULT 30.0,
    eave_depth REAL DEFAULT 1.2,
    parametric_program TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""

# Sample presets to insert
SAMPLE_PRESETS = [
    {
        'name': 'Traditional Kerala Villa',
        'prompt': 'Two-storey traditional Kerala house with pitched clay-tile roof, wooden columns, inner courtyard, carved wooden details, laterite stone walls',
        'style_preset': 'Kerala_traditional',
        'scale': 1.0,
        'roof_slope': 45.0,
        'eave_depth': 1.5,
        'parametric_program': None
    },
    {
        'name': 'Contemporary Kerala Home',
        'prompt': 'Modern Kerala house with clean lines, large windows, flat and sloped roof combination, minimalist details',
        'style_preset': 'Kerala_contemporary',
        'scale': 1.2,
        'roof_slope': 30.0,
        'eave_depth': 1.2,
        'parametric_program': None
    },
    {
        'name': 'Parametric Family House',
        'prompt': '4 bedrooms (1 master), open kitchen-living-dining, 2-car covered parking',
        'style_preset': 'Contemporary_modern',
        'scale': 1.1,
        'roof_slope': 15.0,
        'eave_depth': 0.8,
        'parametric_program': '4 bedrooms, 240 sqm, 2-car parking, plot 12m x 30m, facing east'
    }
]

def create_database(db_path: str = "./db/presets.db"):
    """Create the SQLite database and initialize tables"""
    
    # Ensure the directory exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    # Connect to database (creates file if doesn't exist)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Create presets table
        cursor.execute(CREATE_PRESETS_TABLE)
        print(f"Created presets table in {db_path}")
        
        # Check if sample data already exists
        cursor.execute("SELECT COUNT(*) FROM presets")
        count = cursor.fetchone()[0]
        
        if count == 0:
            print("Inserting sample presets...")
            for preset in SAMPLE_PRESETS:
                cursor.execute("""
                    INSERT INTO presets 
                    (name, prompt, style_preset, scale, roof_slope, eave_depth, parametric_program)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    preset['name'],
                    preset['prompt'],
                    preset['style_preset'],
                    preset['scale'],
                    preset['roof_slope'],
                    preset['eave_depth'],
                    preset['parametric_program']
                ))
            
            conn.commit()
            print(f"Inserted {len(SAMPLE_PRESETS)} sample presets")
        else:
            print(f"Database already contains {count} presets")
        
        # Create indexes for better performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_presets_style ON presets(style_preset)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_presets_created_at ON presets(created_at)")
        
        conn.commit()
        print("Database initialization completed successfully")
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        conn.rollback()
        raise
    
    finally:
        conn.close()

def verify_database(db_path: str = "./db/presets.db"):
    """Verify database structure and content"""
    
    if not os.path.exists(db_path):
        print(f"Database file does not exist: {db_path}")
        return False
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check table structure
        cursor.execute("PRAGMA table_info(presets)")
        columns = cursor.fetchall()
        print(f"Presets table structure:")
        for col in columns:
            print(f"  {col[1]} ({col[2]})")
        
        # Check sample data
        cursor.execute("SELECT name, style_preset FROM presets ORDER BY created_at")
        presets = cursor.fetchall()
        print(f"\nFound {len(presets)} presets:")
        for name, style in presets:
            print(f"  - {name} ({style})")
        
        return True
        
    except Exception as e:
        print(f"Error verifying database: {e}")
        return False
    
    finally:
        conn.close()

def reset_database(db_path: str = "./db/presets.db"):
    """Reset database by deleting and recreating"""
    
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"Deleted existing database: {db_path}")
    
    create_database(db_path)

if __name__ == "__main__":
    import sys
    
    # Default database path
    db_path = "./db/presets.db"
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "verify":
            verify_database(db_path)
        elif command == "reset":
            reset_database(db_path)
        elif command == "create":
            create_database(db_path)
        else:
            print("Usage: python init_db.py [create|verify|reset]")
            print("  create: Create database and initialize tables (default)")
            print("  verify: Check database structure and content")
            print("  reset:  Delete and recreate database")
    else:
        # Default action: create database
        create_database(db_path)
        verify_database(db_path)
