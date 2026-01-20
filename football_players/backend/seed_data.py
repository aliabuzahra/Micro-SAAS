"""
Seed script to populate database with sample data
Run: python seed_data.py
"""
import sys
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine, Base
from app.core.security import get_password_hash
from app.models.user import User
from app.models.venue import Venue
from app.models.match import Match, MatchPlayer, MatchStatus
from app.models.rating import Rating
from datetime import datetime, timedelta
import json

# Create tables
Base.metadata.create_all(bind=engine)

db: Session = SessionLocal()

try:
    # Clear existing data
    print("Clearing existing data...")
    db.query(Rating).delete()
    db.query(MatchPlayer).delete()
    db.query(Match).delete()
    db.query(Venue).delete()
    db.query(User).delete()
    db.commit()
    
    # Create users
    print("Creating users...")
    users = []
    for i in range(1, 11):
        user = User(
            name=f"Player {i}",
            email=f"player{i}@example.com",
            password_hash=get_password_hash("password123"),
            city=["London", "Manchester", "Birmingham", "Liverpool", "Leeds"][i % 5],
            avg_rating=0.0,
            matches_count=0
        )
        db.add(user)
        users.append(user)
    db.commit()
    
    # Create venues
    print("Creating venues...")
    venues = []
    venue_data = [
        {"name": "City Sports Center", "city": "London", "lat": 51.5074, "lng": -0.1278},
        {"name": "United Football Ground", "city": "Manchester", "lat": 53.4808, "lng": -2.2426},
        {"name": "Arena Park", "city": "Birmingham", "lat": 52.4862, "lng": -1.8904},
    ]
    
    for vd in venue_data:
        venue = Venue(
            name=vd["name"],
            city=vd["city"],
            location=json.dumps({"lat": vd["lat"], "lng": vd["lng"]}),
            is_active=True
        )
        db.add(venue)
        venues.append(venue)
    db.commit()
    
    # Create matches
    print("Creating matches...")
    matches = []
    base_time = datetime.utcnow() + timedelta(days=1)
    
    for i in range(5):
        match = Match(
            creator_id=users[i % len(users)].id,
            venue_id=venues[i % len(venues)].id if i < 3 else None,
            city=users[i % len(users)].city,
            location=json.dumps({"lat": 51.5074 + (i * 0.1), "lng": -0.1278 + (i * 0.1)}),
            date_time=base_time + timedelta(days=i, hours=i*2),
            required_players=10,
            status=MatchStatus.OPEN if i < 3 else MatchStatus.FULL
        )
        db.add(match)
        matches.append(match)
    db.commit()
    
    # Add players to matches
    print("Adding players to matches...")
    for i, match in enumerate(matches):
        # Creator is always a player
        db.add(MatchPlayer(match_id=match.id, user_id=match.creator_id))
        
        # Add additional players
        num_players = 8 if i < 3 else 10
        for j in range(1, num_players):
            player_id = users[(i + j) % len(users)].id
            if player_id != match.creator_id:
                db.add(MatchPlayer(match_id=match.id, user_id=player_id))
        
        # Update match status
        if num_players >= match.required_players:
            match.status = MatchStatus.FULL
    
    # Create one completed match with ratings
    print("Creating completed match with ratings...")
    completed_match = Match(
        creator_id=users[0].id,
        venue_id=venues[0].id,
        city=users[0].city,
        location=json.dumps({"lat": 51.5074, "lng": -0.1278}),
        date_time=base_time - timedelta(days=1),
        required_players=10,
        status=MatchStatus.COMPLETED
    )
    db.add(completed_match)
    db.commit()
    
    # Add players to completed match
    for i in range(10):
        db.add(MatchPlayer(match_id=completed_match.id, user_id=users[i].id))
    
    # Create some ratings
    print("Creating ratings...")
    rating_pairs = [
        (0, 1, 5), (0, 2, 4), (0, 3, 5),
        (1, 0, 5), (1, 2, 4), (1, 3, 4),
        (2, 0, 5), (2, 1, 4), (2, 3, 5),
    ]
    
    for from_idx, to_idx, stars in rating_pairs:
        rating = Rating(
            match_id=completed_match.id,
            from_user_id=users[from_idx].id,
            to_user_id=users[to_idx].id,
            stars=stars
        )
        db.add(rating)
    
    db.commit()
    
    # Update user ratings
    print("Updating user ratings...")
    for user in users:
        ratings = db.query(Rating).filter(Rating.to_user_id == user.id).all()
        if ratings:
            avg = sum(r.stars for r in ratings) / len(ratings)
            user.avg_rating = round(avg, 2)
        user.matches_count = db.query(MatchPlayer).filter(MatchPlayer.user_id == user.id).count()
    
    db.commit()
    
    print("✅ Seed data created successfully!")
    print(f"   - {len(users)} users")
    print(f"   - {len(venues)} venues")
    print(f"   - {len(matches) + 1} matches")
    print(f"   - {len(rating_pairs)} ratings")
    
except Exception as e:
    print(f"❌ Error: {e}")
    db.rollback()
    raise
finally:
    db.close()

