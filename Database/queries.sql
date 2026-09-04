-- ==========================================================
-- 1. GRAND TOTAL REVENUE (ADS + IAP COMBINED)
-- ==========================================================
-- The grand total of ad and in-app purchase revenue from all games combined.

SELECT 
    ROUND(
        IFNULL((SELECT SUM(AmountUSD) FROM PLAYER_PURCHASE), 0) + 
        IFNULL((SELECT SUM(EstimatedRevenueUSD) FROM PLAYER_AD_LOG), 0)
    , 2) AS Grand_Total_Revenue_USD;


-- ==========================================================
-- 2. REVENUE PER GAME (IAP, ADS, TOTAL, GAME ID & NAME)
-- ==========================================================
-- Lists the ad, IAP, and total revenue for each game separately. Data inflation is prevented using CTEs (WITH).

WITH PurchaseData AS (
    SELECT p.GameID, SUM(pp.AmountUSD) as TotalIAP
    FROM PLAYER p
    JOIN PLAYER_PURCHASE pp ON p.PlayerID = pp.PlayerID
    GROUP BY p.GameID
),
AdData AS (
    SELECT p.GameID, SUM(pa.EstimatedRevenueUSD) as TotalAds
    FROM PLAYER p
    JOIN PLAYER_AD_LOG pa ON p.PlayerID = pa.PlayerID
    GROUP BY p.GameID
)
SELECT 
    g.GameID,
    g.GameName,
    ROUND(IFNULL(pd.TotalIAP, 0), 2) AS Total_IAP_Revenue,
    ROUND(IFNULL(ad.TotalAds, 0), 2) AS Total_Ads_Revenue,
    ROUND(IFNULL(pd.TotalIAP, 0) + IFNULL(ad.TotalAds, 0), 2) AS Total_Game_Revenue
FROM GAME g
LEFT JOIN PurchaseData pd ON g.GameID = pd.GameID
LEFT JOIN AdData ad ON g.GameID = ad.GameID;


-- ==========================================================
-- 3. TOP 100 PAYING PLAYERS (WHALE ANALYSIS)
-- ==========================================================
-- Top 100 VIP players who spent the most money, their game, and last login dates.

SELECT 
    p.PlayerID,
    p.DisplayName,
    g.GameName,
    SUM(pp.AmountUSD) AS Total_Money_Spent_USD,
    p.LastLogin
FROM PLAYER p
JOIN PLAYER_PURCHASE pp ON p.PlayerID = pp.PlayerID
JOIN GAME g ON p.GameID = g.GameID
GROUP BY p.PlayerID, p.DisplayName, g.GameName, p.LastLogin
ORDER BY Total_Money_Spent_USD DESC
LIMIT 100;


-- ==========================================================
-- 4. AVERAGE PLAYTIME PER GAME
-- ==========================================================
-- Calculates the average time (in minutes) players spend in each game.

SELECT 
    g.GameID,
    g.GameName,
    ROUND(AVG(TIMESTAMPDIFF(MINUTE, ps.StartTime, ps.EndTime)), 2) AS Avg_Playtime_Minutes
FROM GAME g
JOIN PLAYER p ON g.GameID = p.GameID
JOIN PLAYER_SESSION ps ON p.PlayerID = ps.PlayerID
WHERE ps.EndTime IS NOT NULL -- Exclude if no end time
GROUP BY g.GameID, g.GameName;


-- ==========================================================
-- 5. TOP 20 MOST PLAYED USERS (GLOBAL)
-- ==========================================================
-- Finds the top 20 players with the most playtime across the entire system.

WITH PlayerPlaytime AS (
    SELECT 
        p.GameID,
        p.PlayerID,
        p.DisplayName,
        SUM(TIMESTAMPDIFF(MINUTE, ps.StartTime, ps.EndTime)) AS Total_Playtime_Minutes
    FROM PLAYER p
    JOIN PLAYER_SESSION ps ON p.PlayerID = ps.PlayerID
    GROUP BY p.GameID, p.PlayerID, p.DisplayName
)
SELECT 
    g.GameName,
    pp.PlayerID,
    pp.DisplayName,
    pp.Total_Playtime_Minutes
FROM GAME g
JOIN PlayerPlaytime pp ON g.GameID = pp.GameID
ORDER BY pp.Total_Playtime_Minutes DESC
LIMIT 20;


-- ==========================================================
-- 6. TOP 15 EXIT LOCATIONS (CHURN) GLOBALLY
-- ==========================================================
-- Top 15 exit locations globally where players leave the game.

WITH LocationExits AS (
    SELECT 
        tl.GameID,
        tl.LocationName,
        COUNT(ps.SessionID) AS ExitCount
    FROM PLAYER_SESSION ps
    JOIN TELEMETRY_LOCATION tl ON ps.ExitLocationID = tl.LocationID
    GROUP BY tl.GameID, tl.LocationName
)
SELECT 
    g.GameName,
    le.LocationName,
    le.ExitCount
FROM GAME g
JOIN LocationExits le ON g.GameID = le.GameID
ORDER BY le.ExitCount DESC
LIMIT 15;


-- ==========================================================
-- 7. CRASH / FORCE QUIT COUNT PER GAME
-- ==========================================================
-- How many people experienced a crash or force quit per game (If Location is NULL or EndTime is NULL).

SELECT 
    g.GameName,
    COUNT(ps.SessionID) AS Total_Crash_Count
FROM GAME g
JOIN PLAYER p ON g.GameID = p.GameID
JOIN PLAYER_SESSION ps ON p.PlayerID = ps.PlayerID
WHERE ps.ExitLocationID IS NULL OR ps.EndTime IS NULL
GROUP BY g.GameName;


-- ==========================================================
UPDATE PLAYER 
SET IsActive = 0 
WHERE PlayerID = 45;

select * from developer_account;
select * from game;
select * from player;
select * from player_ad_log;
select * from player_inventory;
select * from player_purchase;
select * from player_session;
select * from telemetry_location;
select * from virtual_item;