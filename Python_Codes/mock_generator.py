import mysql.connector
from faker import Faker
from datetime import timedelta
import random

# Faker: generates fake data for testing
fake = Faker()

# Database connection (change password and database name)
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="31800", 
    database="MTGS_Database" 
)
cursor = db.cursor()

def seed_developers(count=1):
    print(f"Adding {count} developer(s)...")
    for _ in range(count):
        company_name = fake.company()
        email = fake.unique.company_email()
        password_hash = fake.sha256()
        
        sql = "INSERT INTO DEVELOPER_ACCOUNT (CompanyName, Email, PasswordHash) VALUES (%s, %s, %s)"
        val = (company_name, email, password_hash)
        cursor.execute(sql, val)
    
    db.commit()  # Important: commit() saves changes to database
    print("Developers added.")

def seed_games(count=2):
    print(f"Adding {count} game(s)...")
    
    # Get real developer IDs from database (do not use random numbers)
    cursor.execute("SELECT DeveloperID FROM DEVELOPER_ACCOUNT")
    developer_ids = [row[0] for row in cursor.fetchall()]
    
    if not developer_ids:
        print("Error: No developers found in the system; cannot add games!")
        return

    game_titles = ["Balloon UP", "Fields of Fortune", "Cake Defence", "Neon Racer", "Pixel Quest"]
    
    for _ in range(count):
        dev_id = random.choice(developer_ids)
        game_name = f"{random.choice(game_titles)} {random.randint(100, 999)}"
        api_key = fake.sha256()[:32]  # 32-character API key
        
        sql = "INSERT INTO GAME (DeveloperID, GameName, APIKey) VALUES (%s, %s, %s)"
        val = (dev_id, game_name, api_key)
        cursor.execute(sql, val)
    
    db.commit()
    print("Games added.")

def seed_players(count=50):
    print(f"Adding {count} player(s)...")
    
    cursor.execute("SELECT GameID FROM GAME")
    game_ids = [row[0] for row in cursor.fetchall()]
    
    if not game_ids:
        print("Error: No games found in the system; cannot add players!")
        return

    for _ in range(count):
        game_id = random.choice(game_ids)
        auth_id = fake.uuid4()  # Unique device identifier
        display_name = fake.user_name()
        current_level = random.randint(1, 100)
        currency_balance = random.randint(0, 50000)
        # Random login date within last 30 days
        last_login = fake.date_time_between(start_date='-30d', end_date='now') 
        
        sql = """INSERT INTO PLAYER 
                 (GameID, AuthID, DisplayName, CurrentLevel, CurrencyBalance, LastLogin) 
                 VALUES (%s, %s, %s, %s, %s, %s)"""
        val = (game_id, auth_id, display_name, current_level, currency_balance, last_login)
        
        # Handle duplicate entries (rare case)
        try:
            cursor.execute(sql, val)
        except mysql.connector.IntegrityError:
            pass  # Skip if duplicate
            
    db.commit()
    print("Players added.")

def seed_virtual_items(items_per_game=5):
    print(f"Adding {items_per_game} virtual items per game...")
    
    cursor.execute("SELECT GameID FROM GAME")
    game_ids = [row[0] for row in cursor.fetchall()]
    
    if not game_ids:
        print("Error: No games found in the system; cannot add virtual items!")
        return

    item_types = ["Skin", "Weapon", "PowerUp", "Currency", "LootBox"]
    adjectives = ["Epic", "Legendary", "Rare", "Common", "Magic", "Dark", "Golden"]
    nouns = ["Sword", "Armor", "Shield", "Boots", "Ring", "Helmet", "Amulet", "Coins", "Gems"]

    for game_id in game_ids:
        for _ in range(items_per_game):
            item_type = random.choice(item_types)
            item_name = f"{random.choice(adjectives)} {random.choice(nouns)}"
            base_price = random.randint(50, 5000)  # In-game currency price
            is_active = random.choice([True, True, True, True, False])  # 80% chance active
            
            sql = """INSERT INTO VIRTUAL_ITEM 
                     (GameID, ItemName, ItemType, BasePrice, IsActive) 
                     VALUES (%s, %s, %s, %s, %s)"""
            val = (game_id, item_name, item_type, base_price, is_active)
            cursor.execute(sql, val)
            
    db.commit()
    print("Virtual items added.")

def seed_telemetry_locations(locations_list):
    print("Adding telemetry locations...")
    cursor.execute("SELECT GameID FROM GAME")
    game_ids = [row[0] for row in cursor.fetchall()]
    
    if not game_ids:
        print("Error: No games found in the system; cannot add locations!")
        return

    for game_id in game_ids:
        for loc_name in locations_list:
            sql = "INSERT INTO TELEMETRY_LOCATION (GameID, LocationName) VALUES (%s, %s)"
            val = (game_id, loc_name)
            cursor.execute(sql, val)
            
    db.commit()
    print("Telemetry locations added.")

def seed_player_inventory(items_per_player=3):
    print(f"Assigning up to {items_per_player} random inventory items to each player...")
    
    cursor.execute("SELECT PlayerID, GameID FROM PLAYER")
    players = cursor.fetchall()
    
    cursor.execute("SELECT ItemID, GameID FROM VIRTUAL_ITEM")
    items = cursor.fetchall()
    
    # Group items by game ID for faster access
    game_items = {}
    for item_id, game_id in items:
        if game_id not in game_items:
            game_items[game_id] = []
        game_items[game_id].append(item_id)

    for player_id, game_id in players:
        available_items = game_items.get(game_id, [])
        
        if not available_items:
            continue
            
        sample_count = min(items_per_player, len(available_items))
        chosen_items = random.sample(available_items, sample_count)
        
        for item_id in chosen_items:
            quantity = random.randint(1, 5)  # 1-5 of each item
            
            sql = "INSERT INTO PLAYER_INVENTORY (PlayerID, ItemID, Quantity) VALUES (%s, %s, %s)"
            val = (player_id, item_id, quantity)
            cursor.execute(sql, val)
            
    db.commit()
    print("Player inventories successfully populated.")

def seed_player_sessions(sessions_per_player=5):
    print(f"Creating on average {sessions_per_player} sessions per player...")
    
    cursor.execute("SELECT PlayerID, GameID FROM PLAYER")
    players = cursor.fetchall()
    
    cursor.execute("SELECT LocationID, GameID FROM TELEMETRY_LOCATION")
    locations = cursor.fetchall()
    
    # Group locations by game ID
    game_locations = {}
    for loc_id, game_id in locations:
        if game_id not in game_locations:
            game_locations[game_id] = []
        game_locations[game_id].append(loc_id)

    for player_id, game_id in players:
        available_locations = game_locations.get(game_id, [])
        # Random session count for realism
        session_count = random.randint(1, sessions_per_player)
        
        for _ in range(session_count):
            # Session start: random date within last 30 days
            start_time = fake.date_time_between(start_date='-30d', end_date='now')
            
            # Session duration: 1 to 180 minutes
            play_duration_minutes = random.randint(1, 180)
            end_time = start_time + timedelta(minutes=play_duration_minutes)
            
            # Exit location: 90% normal exit, 10% crash/force quit (NULL)
            exit_location = None
            if available_locations and random.random() < 0.90:
                exit_location = random.choice(available_locations)
                
            sql = """INSERT INTO PLAYER_SESSION 
                     (PlayerID, StartTime, EndTime, ExitLocationID) 
                     VALUES (%s, %s, %s, %s)"""
            val = (player_id, start_time, end_time, exit_location)
            cursor.execute(sql, val)
            
    db.commit()
    print("Player session logs successfully added.")

def seed_player_purchases(max_purchases_per_player=3):
    print("Seeding player purchase data...")
    
    cursor.execute("SELECT PlayerID, GameID FROM PLAYER")
    players = cursor.fetchall()
    
    cursor.execute("SELECT ItemID, GameID FROM VIRTUAL_ITEM")
    items = cursor.fetchall()
    
    # Group items by game ID
    game_items = {}
    for item_id, game_id in items:
        if game_id not in game_items:
            game_items[game_id] = []
        game_items[game_id].append(item_id)

    # Standard mobile game price tiers
    price_tiers = [0.99, 1.99, 2.99, 3.99, 4.99, 9.99, 19.99, 24.99, 49.99, 99.99]

    for player_id, game_id in players:
        available_items = game_items.get(game_id, [])
        if not available_items:
            continue
            
        # Realism filter: only 10% of players spend money
        if random.random() > 0.10:
            continue
            
        # Spending players make 1 to max_purchases purchases
        purchase_count = random.randint(1, max_purchases_per_player)
        
        for _ in range(purchase_count):
            item_id = random.choice(available_items)
            amount_usd = random.choice(price_tiers)
            purchase_date = fake.date_time_between(start_date='-30d', end_date='now')
            
            sql = """INSERT INTO PLAYER_PURCHASE 
                     (PlayerID, ItemID, AmountUSD, PurchaseDate) 
                     VALUES (%s, %s, %s, %s)"""
            val = (player_id, item_id, amount_usd, purchase_date)
            cursor.execute(sql, val)
            
    db.commit()
    print("Purchase logs successfully added.")

def seed_player_ad_log(max_ads_per_player=10):
    print("Seeding player ad watch logs...")
    
    cursor.execute("SELECT PlayerID, GameID FROM PLAYER")
    players = cursor.fetchall()
    
    cursor.execute("SELECT LocationID, GameID FROM TELEMETRY_LOCATION")
    locations = cursor.fetchall()
    
    # Group locations by game ID
    game_locations = {}
    for loc_id, game_id in locations:
        if game_id not in game_locations:
            game_locations[game_id] = []
        game_locations[game_id].append(loc_id)

    ad_types = ["Rewarded", "Interstitial", "Banner"]

    for player_id, game_id in players:
        available_locations = game_locations.get(game_id, [])
        
        # Realism: only 85% of players watch ads
        if random.random() > 0.85:
            continue
            
        ad_count = random.randint(1, max_ads_per_player)
        
        for _ in range(ad_count):
            ad_type = random.choice(ad_types)
            duration = random.choice([15, 30, 45]) if ad_type != "Banner" else random.randint(5, 60)
            
            # Ad revenue (eCPM-based: 0.005$ - 0.035$)
            revenue = round(random.uniform(0.005, 0.035), 4)
            watched_at = fake.date_time_between(start_date='-30d', end_date='now')
            
            # Ad location from this game's locations
            location_id = None
            if available_locations:
                location_id = random.choice(available_locations)
                
            sql = """INSERT INTO PLAYER_AD_LOG 
                     (PlayerID, LocationID, AdType, DurationSeconds, EstimatedRevenueUSD, WatchedAt) 
                     VALUES (%s, %s, %s, %s, %s, %s)"""
            val = (player_id, location_id, ad_type, duration, revenue, watched_at)
            cursor.execute(sql, val)
            
    db.commit()
    print("Ad logs successfully added.")

def reset_database():
    print("Resetting database (starting TRUNCATE operations)...")
    try:
        # Disable foreign key checks temporarily to avoid constraint errors
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
        
        # List of all tables
        tables = [
            "PLAYER_AD_LOG", "PLAYER_PURCHASE", "PLAYER_SESSION", 
            "PLAYER_INVENTORY", "TELEMETRY_LOCATION", "VIRTUAL_ITEM", 
            "PLAYER", "GAME", "DEVELOPER_ACCOUNT"
        ]
        
        # Clear all tables and reset IDs
        for table in tables:
            cursor.execute(f"TRUNCATE TABLE {table};")
            
        # Re-enable foreign key checks
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
        
        print("All tables cleared and IDs reset to 1. ✅")
    except mysql.connector.Error as err:
        print(f"Error during reset: {err}")

standard_locations = [
    "Main_Menu", 
    "Shop_Screen", 
    "Settings_Menu", 
    "Pause_Screen", 
    "GameOver_Screen", 
    "Level_1", 
    "Level_2", 
    "Level_3"
]

# Main execution block
if __name__ == "__main__":
    try:

        # Step 1: Reset database
        # reset_database()
        
        # Step 2: Seed data with desired quantities
        # seed_developers(2)            # 2 developers
        # seed_games(3)                 # 3 games
        # seed_players(2000)            # 2000 players
        # seed_virtual_items(20)        # 20 items per game
        # seed_telemetry_locations(standard_locations)    # locations per game
        # seed_player_inventory(3)      # 3 items per player
        # seed_player_sessions(5)       # average 5 sessions per player
        # seed_player_purchases(3)      # 10% players spend money
        # seed_player_ad_log(20)        # 85% players watch ads
        
        print("All data created successfully! ✅")
        
    except mysql.connector.Error as err:
        print(f"Error occurred: {err}")
    finally:
        cursor.close()
        db.close()