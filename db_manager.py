#!/usr/bin/env python3
"""
Database management script for EduMath AI Platform.
Provides utilities for database operations during development.
"""
import os
import sys
from datetime import datetime, timedelta
from flask_migrate import init, migrate, upgrade, downgrade
from app import create_app
from app.extensions import db
from app.models import User, Exercise, Progress, ChatConversation, Class, UploadedFile, Notification

def create_admin_user():
    """Create an admin user interactively."""
    app = create_app()
    with app.app_context():
        print("Creating admin user...")
        
        email = input("Enter admin email: ").strip()
        if not email:
            print("Email is required")
            return
        
        # Check if user exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            print(f"User with email {email} already exists")
            return
        
        full_name = input("Enter full name: ").strip()
        password = input("Enter password: ").strip()
        
        if not password:
            print("Password is required")
            return
        
        # Parse full name into first and last name
        name_parts = full_name.split(' ', 1)
        first_name = name_parts[0] if name_parts else ''
        last_name = name_parts[1] if len(name_parts) > 1 else ''
        
        admin_user = User(
            email=email,
            role='admin'
        )
        # Set profile data directly
        if not admin_user.profile_data:
            admin_user.profile_data = {}
        admin_user.profile_data['first_name'] = first_name
        admin_user.profile_data['last_name'] = last_name
        admin_user.set_password(password)
        
        try:
            db.session.add(admin_user)
            db.session.commit()
            print(f"✓ Admin user {email} created successfully!")
        except Exception as e:
            print(f"✗ Error creating admin user: {e}")
            db.session.rollback()

def reset_database():
    """Reset the database (drop all tables and recreate)."""
    app = create_app()
    with app.app_context():
        response = input("This will delete ALL data. Are you sure? (type 'yes' to confirm): ")
        if response.lower() != 'yes':
            print("Operation cancelled")
            return
        
        print("Dropping all tables...")
        db.drop_all()
        
        print("Creating all tables...")
        db.create_all()
        
        print("✓ Database reset complete!")

def seed_sample_data():
    """Seed the database with sample data for development."""
    app = create_app()
    with app.app_context():
        print("Seeding sample data...")
        
        # Create sample users
        users_data = [
            {
                'email': 'admin@edumath-ai.com',
                'full_name': 'System Administrator',
                'role': 'admin',
                'password': 'admin123'
            },
            {
                'email': 'prof1@edumath-ai.com',
                'full_name': 'Dr. Sarah Johnson',
                'role': 'professor',
                'password': 'professor123'
            },
            {
                'email': 'prof2@edumath-ai.com',
                'full_name': 'Dr. Michael Chen',
                'role': 'professor',
                'password': 'professor123'
            },
            {
                'email': 'student1@edumath-ai.com',
                'full_name': 'Alice Cooper',
                'role': 'student',
                'password': 'student123'
            },
            {
                'email': 'student2@edumath-ai.com',
                'full_name': 'Bob Wilson',
                'role': 'student',
                'password': 'student123'
            },
            {
                'email': 'student3@edumath-ai.com',
                'full_name': 'Charlie Brown',
                'role': 'student',
                'password': 'student123'
            }
        ]
        
        created_users = {}
        for user_data in users_data:
            existing_user = User.query.filter_by(email=user_data['email']).first()
            if not existing_user:
                # Parse full name into first and last name
                name_parts = user_data['full_name'].split(' ', 1)
                first_name = name_parts[0] if name_parts else ''
                last_name = name_parts[1] if len(name_parts) > 1 else ''
                
                user = User(
                    email=user_data['email'],
                    role=user_data['role']
                )
                # Set profile data directly
                if not user.profile_data:
                    user.profile_data = {}
                user.profile_data['first_name'] = first_name
                user.profile_data['last_name'] = last_name
                user.set_password(user_data['password'])
                db.session.add(user)
                created_users[user_data['role'] + '_' + user_data['email'].split('@')[0]] = user
        
        try:
            db.session.commit()
            print("✓ Sample users created")
        except Exception as e:
            print(f"✗ Error creating users: {e}")
            db.session.rollback()
            return
        
        # Refresh users from database
        admin = User.query.filter_by(email='admin@edumath-ai.com').first()
        prof1 = User.query.filter_by(email='prof1@edumath-ai.com').first()
        prof2 = User.query.filter_by(email='prof2@edumath-ai.com').first()
        student1 = User.query.filter_by(email='student1@edumath-ai.com').first()
        student2 = User.query.filter_by(email='student2@edumath-ai.com').first()
        student3 = User.query.filter_by(email='student3@edumath-ai.com').first()
        
        # Create sample exercises
        # Ensure we have at least one professor or admin for created_by
        if not prof1 and not admin:
            print("✗ Error: No professor or admin found. Cannot create exercises.")
            return
        
        exercises_data = [
            {
                'title': 'Basic Addition',
                'description': 'Practice basic addition problems',
                'questions': [{'id': 1, 'text': 'Solve: 5 + 3 = ?', 'type': 'short_answer'}],
                'solutions': [{'id': 1, 'answer': '8', 'explanation': '5 + 3 = 8'}],
                'difficulty': 'easy',
                'subject': 'Arithmetic',
                'max_score': 10.0,
                'created_by': prof1.id if prof1 else admin.id
            },
            {
                'title': 'Multiplication Tables',
                'description': 'Practice multiplication tables',
                'questions': [{'id': 1, 'text': 'Solve: 7 × 8 = ?', 'type': 'short_answer'}],
                'solutions': [{'id': 1, 'answer': '56', 'explanation': '7 × 8 = 56'}],
                'difficulty': 'easy',
                'subject': 'Arithmetic',
                'max_score': 15.0,
                'created_by': prof1.id if prof1 else admin.id
            },
            {
                'title': 'Linear Equations',
                'description': 'Solve linear equations',
                'questions': [{'id': 1, 'text': 'Solve for x: 2x + 5 = 13', 'type': 'short_answer'}],
                'solutions': [{'id': 1, 'answer': 'x = 4', 'explanation': '2x + 5 = 13, so 2x = 8, therefore x = 4'}],
                'difficulty': 'medium',
                'subject': 'Algebra',
                'max_score': 20.0,
                'created_by': prof1.id if prof1 else admin.id
            },
            {
                'title': 'Quadratic Equations',
                'description': 'Solve quadratic equations using the quadratic formula',
                'questions': [{'id': 1, 'text': 'Solve: x² - 5x + 6 = 0', 'type': 'short_answer'}],
                'solutions': [{'id': 1, 'answer': 'x = 2 or x = 3', 'explanation': 'Factoring: (x-2)(x-3) = 0, so x = 2 or x = 3'}],
                'difficulty': 'medium',
                'subject': 'Algebra',
                'max_score': 25.0,
                'created_by': prof2.id if prof2 else admin.id
            },
            {
                'title': 'Pythagorean Theorem',
                'description': 'Apply the Pythagorean theorem to find missing sides',
                'questions': [{'id': 1, 'text': 'In a right triangle, if a = 3 and b = 4, find c.', 'type': 'short_answer'}],
                'solutions': [{'id': 1, 'answer': 'c = 5', 'explanation': 'c² = a² + b² = 3² + 4² = 9 + 16 = 25, so c = 5'}],
                'difficulty': 'medium',
                'subject': 'Geometry',
                'max_score': 20.0,
                'created_by': prof1.id if prof1 else admin.id
            },
            {
                'title': 'Calculus Derivatives',
                'description': 'Find derivatives of polynomial functions',
                'questions': [{'id': 1, 'text': 'Find the derivative of f(x) = 3x² + 2x - 1', 'type': 'short_answer'}],
                'solutions': [{'id': 1, 'answer': "f'(x) = 6x + 2", 'explanation': "Using power rule: d/dx(3x²) = 6x, d/dx(2x) = 2, d/dx(-1) = 0"}],
                'difficulty': 'hard',
                'subject': 'Calculus',
                'max_score': 30.0,
                'created_by': prof2.id if prof2 else admin.id
            }
        ]
        
        created_exercises = []
        for exercise_data in exercises_data:
            exercise = Exercise(**exercise_data)
            exercise.is_published = True
            exercise.type = 'short_answer'  # Set exercise type
            exercise.tags = [exercise_data['subject'].lower()]  # Set tags
            db.session.add(exercise)
            created_exercises.append(exercise)
        
        try:
            db.session.commit()
            print("✓ Sample exercises created")
        except Exception as e:
            print(f"✗ Error creating exercises: {e}")
            db.session.rollback()
            return
        
        # Create sample classes
        if prof1 and prof2:
            classes_data = [
                {
                    'name': 'Algebra I - Fall 2024',
                    'description': 'Introduction to algebraic concepts and problem solving',
                    'professor_id': prof1.id,
                    'subject': 'Algebra',
                    'class_code': 'ALG001',
                    'max_students': 30
                },
                {
                    'name': 'Geometry - Fall 2024',
                    'description': 'Fundamental principles of geometry',
                    'professor_id': prof1.id,
                    'subject': 'Geometry',
                    'class_code': 'GEO001',
                    'max_students': 25
                },
                {
                    'name': 'Calculus I - Fall 2024',
                    'description': 'Introduction to differential and integral calculus',
                    'professor_id': prof2.id,
                    'subject': 'Calculus',
                    'class_code': 'CALC001',
                    'max_students': 20
                }
            ]
            
            for class_data in classes_data:
                class_obj = Class(**class_data)
                db.session.add(class_obj)
            
            try:
                db.session.commit()
                print("✓ Sample classes created")
            except Exception as e:
                print(f"✗ Error creating classes: {e}")
                db.session.rollback()
                return
        
        # Create some sample progress for students
        if student1 and created_exercises:
            for i, exercise in enumerate(created_exercises[:3]):  # First 3 exercises
                progress = Progress(
                    student_id=student1.id,
                    exercise_id=exercise.id,
                    status='completed',
                    score=85.0 + (i * 5),  # 85, 90, 95
                    attempts=1,
                    time_spent=120 + (i * 30)  # 2-3.5 minutes
                )
                db.session.add(progress)
        
        try:
            db.session.commit()
            print("✓ Sample progress data created")
        except Exception as e:
            print(f"✗ Error creating progress: {e}")
            db.session.rollback()
        
        print("\n" + "=" * 50)
        print("✓ Sample data seeding complete!")
        print("Sample accounts created:")
        print("  Admin: admin@edumath-ai.com / admin123")
        print("  Professor 1: prof1@edumath-ai.com / professor123")
        print("  Professor 2: prof2@edumath-ai.com / professor123")
        print("  Student 1: student1@edumath-ai.com / student123")
        print("  Student 2: student2@edumath-ai.com / student123")
        print("  Student 3: student3@edumath-ai.com / student123")
        print("=" * 50)

def show_stats():
    """Show database statistics."""
    app = create_app()
    with app.app_context():
        print("Database Statistics:")
        print("=" * 30)
        print(f"Users: {User.query.count()}")
        print(f"  - Admins: {User.query.filter_by(role='admin').count()}")
        print(f"  - Professors: {User.query.filter_by(role='professor').count()}")
        print(f"  - Students: {User.query.filter_by(role='student').count()}")
        print(f"Exercises: {Exercise.query.count()}")
        print(f"Student Progress: {Progress.query.count()}")
        print(f"Chat Conversations: {ChatConversation.query.count()}")
        print(f"Classes: {Class.query.count()}")
        print(f"Uploaded Files: {UploadedFile.query.count()}")
        print(f"Notifications: {Notification.query.count()}")

def main():
    """Main CLI interface."""
    if len(sys.argv) < 2:
        print("EduMath AI Platform - Database Management")
        print("Usage: python db_manager.py <command>")
        print("\nAvailable commands:")
        print("  init        - Initialize database migrations")
        print("  migrate     - Generate a new migration")
        print("  upgrade     - Apply migrations")
        print("  downgrade   - Rollback last migration")
        print("  reset       - Reset database (WARNING: deletes all data)")
        print("  seed        - Seed database with sample data")
        print("  admin       - Create admin user")
        print("  stats       - Show database statistics")
        return
    
    command = sys.argv[1].lower()
    
    if command == 'init':
        app = create_app()
        with app.app_context():
            init()
            print("✓ Database migrations initialized")
    
    elif command == 'migrate':
        message = sys.argv[2] if len(sys.argv) > 2 else "Auto migration"
        app = create_app()
        with app.app_context():
            migrate(message=message)
            print(f"✓ Migration created: {message}")
    
    elif command == 'upgrade':
        app = create_app()
        with app.app_context():
            upgrade()
            print("✓ Database upgraded")
    
    elif command == 'downgrade':
        app = create_app()
        with app.app_context():
            downgrade()
            print("✓ Database downgraded")
    
    elif command == 'reset':
        reset_database()
    
    elif command == 'seed':
        seed_sample_data()
    
    elif command == 'admin':
        create_admin_user()
    
    elif command == 'stats':
        show_stats()
    
    else:
        print(f"Unknown command: {command}")
        print("Use 'python db_manager.py' to see available commands")

if __name__ == '__main__':
    main()
