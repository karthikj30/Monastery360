from . import db
from .merchandise_models import Merchandise
from .models import Guide, User

def add_clothing_items():
    # First, get or create a default guide
    default_user = User.query.filter_by(email='itihaasdairy@gmail.com').first()
    if not default_user:
        default_user = User(
            email='itihaasdairy@gmail.com',
            password='admin123'
        )
        db.session.add(default_user)
        db.session.flush()  # Get the user ID

    default_guide = Guide.query.filter_by(user_id=default_user.id).first()
    if not default_guide:
        default_guide = Guide(
            user_id=default_user.id,
            name='Admin Guide',
            phone='1234567890',
            experience=5,
            languages='English,Hindi'
        )
        db.session.add(default_guide)
        db.session.flush()  # Get the guide ID

    # Seed Sikkim cultural products across categories.
    # Save the provided images into project/website/static/merchandise/ using the filenames below.
    products = [
        # Clothing (traditional attire)
        {
            'name': 'Lepcha Dumvum Attire',
            'description': 'Traditional Lepcha men’s attire with handwoven patterns and accessories.',
            'price': 3299.00,
            'stock': 20,
            'category': 'clothing',
            'image_url': '1.jpg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Bhutia Bakhu Set (Couple)',
            'description': 'Classic Bhutia bakhu outfits with colorful pangden and brocade waistcoat.',
            'price': 7499.00,
            'stock': 10,
            'category': 'clothing',
            'image_url': '2.jpg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Sherpa Chhuba Attire',
            'description': 'Sherpa traditional chhuba with woven bags and handcrafted accessories.',
            'price': 4599.00,
            'stock': 15,
            'category': 'clothing',
            'image_url': '3.jpeg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Tibetan Dress With Shamo Hat',
            'description': 'Vibrant Tibetan dress set paired with the traditional shamo hat.',
            'price': 3899.00,
            'stock': 18,
            'category': 'clothing',
            'image_url': '4.jpg',
            'guide_id': default_guide.id
        },

        # Accessories (jewellery, diary, bamboo desk set)
        {
            'name': 'Tibetan Gold-Tone Earrings',
            'description': 'Handcrafted earrings inspired by Tibetan motifs with colorful stones.',
            'price': 1199.00,
            'stock': 35,
            'category': 'accessories',
            'image_url': '5.jpg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Traditional Dokho Bracelet',
            'description': 'Ethnic dokho bracelet with turquoise and coral beads in oxidized finish.',
            'price': 1599.00,
            'stock': 25,
            'category': 'accessories',
            'image_url': '6.jpg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Ghau Amulet Pendant',
            'description': 'Prayer box pendant embellished with turquoise and coral detailing.',
            'price': 2499.00,
            'stock': 20,
            'category': 'accessories',
            'image_url': '7.jpeg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Handmade Leather Journal',
            'description': 'Vintage leather diary with wrap tie – perfect for travel notes.',
            'price': 899.00,
            'stock': 40,
            'category': 'accessories',
            'image_url': '8.jpeg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Bamboo Desk Organizer Set',
            'description': 'Eco-friendly bamboo craft set: pen stands and trays from Sikkim artisans.',
            'price': 1499.00,
            'stock': 22,
            'category': 'accessories',
            'image_url': '9.jpeg',
            'guide_id': default_guide.id
        },

        # Souvenirs (crafts, magnets, bells, statues)
        {
            'name': 'Hand-Painted Paper Mâché Box',
            'description': 'Colorful hand-painted souvenir box inspired by Himalayan art.',
            'price': 699.00,
            'stock': 50,
            'category': 'souvenirs',
            'image_url': '10.jpeg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Mini Prayer Wheel',
            'description': 'Decorative prayer wheel for table or shelf, metal with inlays.',
            'price': 1299.00,
            'stock': 28,
            'category': 'souvenirs',
            'image_url': '11.jpeg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Sikkim Monastery Fridge Magnet Set',
            'description': 'Set of magnets featuring Rumtek and other iconic monasteries.',
            'price': 399.00,
            'stock': 60,
            'category': 'souvenirs',
            'image_url': '12.jpg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Bronze Bell Keychain',
            'description': 'Hanging keychain with miniature bronze prayer bell.',
            'price': 249.00,
            'stock': 100,
            'category': 'souvenirs',
            'image_url': '13.jpg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Seated Buddha with Prayer Wheel',
            'description': 'Bronze-finish Buddha statue holding a prayer wheel – souvenir piece.',
            'price': 3499.00,
            'stock': 12,
            'category': 'souvenirs',
            'image_url': '14.jpg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Traditional Bamboo Baskets (Set of 3)',
            'description': 'Handwoven bamboo baskets by local artisans of Sikkim.',
            'price': 1199.00,
            'stock': 18,
            'category': 'souvenirs',
            'image_url': '15.jpg',
            'guide_id': default_guide.id
        },
        {
            'name': 'Sikkim Scenic Keychain',
            'description': 'Souvenir keychain featuring Sikkim typography and mountains.',
            'price': 149.00,
            'stock': 120,
            'category': 'souvenirs',
            'image_url': '16.jpg',
            'guide_id': default_guide.id
        }
    ]

    # Clear existing merchandise and seed
    Merchandise.query.delete()
    
    for item in products:
        merchandise = Merchandise(**item)
        db.session.add(merchandise)
    
    db.session.commit()
    print("Sikkim cultural merchandise added successfully!")