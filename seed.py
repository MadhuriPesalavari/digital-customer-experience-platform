from app import app, db, Customer, Interaction

with app.app_context():
    db.drop_all()
    db.create_all()

    customers = [
        Customer(
            name="Ananya Rao",
            email="ananya@example.com",
            age=24,
            city="Bengaluru",
            preferred_channel="Email"
        ),
        Customer(
            name="Rahul Sharma",
            email="rahul@example.com",
            age=31,
            city="Hyderabad",
            preferred_channel="WhatsApp"
        ),
        Customer(
            name="Priya Nair",
            email="priya@example.com",
            age=27,
            city="Chennai",
            preferred_channel="Web"
        ),
        Customer(
            name="Arjun Kumar",
            email="arjun@example.com",
            age=35,
            city="Pune",
            preferred_channel="Email"
        ),
        Customer(
            name="Sneha Patel",
            email="sneha@example.com",
            age=29,
            city="Mumbai",
            preferred_channel="WhatsApp"
        )
    ]

    db.session.add_all(customers)
    db.session.commit()

    interactions = [
        Interaction(
            customer_id=customers[0].id,
            interaction_type="Purchase",
            channel="Web",
            product="Premium Plan",
            amount=12000,
            sentiment="Positive",
            notes="Upgraded after trial"
        ),
        Interaction(
            customer_id=customers[0].id,
            interaction_type="Support",
            channel="Email",
            product="Premium Plan",
            amount=0,
            sentiment="Positive",
            notes="Issue resolved"
        ),
        Interaction(
            customer_id=customers[1].id,
            interaction_type="Purchase",
            channel="Mobile",
            product="Standard Plan",
            amount=3500,
            sentiment="Positive",
            notes="New subscription"
        ),
        Interaction(
            customer_id=customers[1].id,
            interaction_type="Support",
            channel="WhatsApp",
            product="Standard Plan",
            amount=0,
            sentiment="Negative",
            notes="Delayed response"
        ),
        Interaction(
            customer_id=customers[2].id,
            interaction_type="Website Visit",
            channel="Web",
            product="Analytics Add-on",
            amount=0,
            sentiment="Neutral",
            notes="Viewed pricing"
        ),
        Interaction(
            customer_id=customers[3].id,
            interaction_type="Purchase",
            channel="Mobile",
            product="Enterprise Plan",
            amount=18000,
            sentiment="Positive",
            notes="Annual subscription"
        ),
        Interaction(
            customer_id=customers[4].id,
            interaction_type="Demo",
            channel="Web",
            product="AI Insights",
            amount=0,
            sentiment="Positive",
            notes="Interested in recommendations"
        )
    ]

    db.session.add_all(interactions)
    db.session.commit()

    for customer in customers:
        total = sum(float(x.amount or 0) for x in customer.interactions)
        count = len(customer.interactions)

        if total >= 10000:
            customer.segment = "High Value"
        elif count >= 8:
            customer.segment = "Engaged"
        elif count == 0:
            customer.segment = "New"
        else:
            customer.segment = "Regular"

    db.session.commit()
    print("Database seeded successfully.")
