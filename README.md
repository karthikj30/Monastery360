# Monastery360 - Sikkim Monasteries Explorer

<img width="1901" height="902" alt="image" src="https://github.com/user-attachments/assets/170aa44e-c2e0-44f9-8c0e-a3006ab88f66" />

<!-- ARCH-OVERVIEW:START -->
## 🏗️ Architecture at a Glance

**Live app:** [monastery360-qzdt.onrender.com](https://monastery360-qzdt.onrender.com) (Render free tier, may take ~30 s to wake)

### Architecture diagram

```mermaid
flowchart LR
    T["Traveller"] --> UI["Jinja templates · Bootstrap<br/>360° / VR views · Leaflet + Google Maps"]
    UI --> APP["Flask app (blueprints)<br/>auth · views · guide · merchandise · payment · chatbot"]
    APP --> DB[("SQLAlchemy (SQLite)<br/>users · tour packages · guides · merchandise · orders")]
    APP --> I18N["Flask-Babel<br/>multi-language UI"]
    APP --> NEWS["GNews API<br/>Sikkim news"]
    APP --> MSG["Flask-Mail + WhatsApp (pywhatkit)<br/>scheduled messages"]
    APP --> OA["Authlib OAuth sign-in"]
    APP --> BOT["Menu-driven chatbot<br/>monastery info + transport tips"]
```

### Basic workflow

1. Travellers explore Sikkim's monasteries through **360° / VR views**, descriptions and an **interactive map**.
2. They sign in (email or OAuth) and book **tour packages** or **guides**.
3. The **merchandise** shop has a cart, orders and a payment step.
4. A **chatbot** lists monasteries, shows details and suggests the best way to get there.
5. Booking confirmations and reminders go out by **email** and **WhatsApp** on a schedule. The interface is translated with Flask-Babel, and a news feed shows local updates.

### Tech stack

| Layer | Technologies |
|---|---|
| Backend | Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Flask-Migrate, Gunicorn |
| Database | SQLite (SQLAlchemy ORM) |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap, Leaflet, Google Maps API |
| i18n | Flask-Babel |
| Messaging | Flask-Mail, pywhatkit (WhatsApp), `schedule` |
| Auth | Flask-Login, Authlib (OAuth) |
| APIs | GNews API |
| Hosting | Render (`render.yaml`, `Procfile`) |

### Algorithms

| Technique | Purpose |
|---|---|
| **Rule-based chatbot** (menu options) | Monastery information and travel help |
| **Transport recommendation rule** | Taxi if the airport is within 15 km, otherwise train/bus then local transport |
| **Scheduled jobs** | Automatic email and WhatsApp reminders |
| **Cart and order totals** | Merchandise checkout |

No machine-learning model is used.
<!-- ARCH-OVERVIEW:END -->

## 🌟 Overview

<img width="1906" height="904" alt="image" src="https://github.com/user-attachments/assets/779bf5ba-9a80-4c41-bb87-a19b6187a5ed" />

Monastery360 is a comprehensive Sikkim monasteries exploration platform that connects travelers with Sikkim's rich Buddhist heritage, monasteries, and spiritual sites. The platform offers guided tours, merchandise, interactive maps, and a unique reward system to enhance the spiritual tourism experience.

## Background

Sikkim is home to over 200 monasteries, many of which date back to the 17th and 18th centuries. These monasteries are rich in history, architecture, and spiritual significance. While some efforts have been made to preserve murals and digitize rare documents, there is no unified digital platform that offers tourists and researchers immersive access to these cultural treasures.

## Proposed Solution

Monastery360: A Digital Heritage Platform for Sikkim’s Monasteries

### Key Features
- Virtual Tours: 360° panoramic views of monastery interiors and surroundings.
- Narrated walkthroughs in multiple languages.
- Interactive Map: Geo-tagged monastery locations with travel routes and nearby attractions.
- Integration with local transport and tourism services.
- Digital Archives: Scanned manuscripts, murals, and historical documents.
- AI-powered search and categorization.
- Smart Audio Guide App: Location-based audio guides using Bluetooth beacons or GPS.
- Offline mode for remote areas.
- Cultural Calendar: Events, festivals, and rituals schedule.
- Booking and participation options for tourists.

## Impact

- Boosts tourism by making monasteries more accessible.
- Preserves endangered cultural assets digitally.
- Empowers local communities through participatory archiving.
- Supports educational and spiritual exploration globally.

## 🏛️ Features

<img width="1907" height="910" alt="image" src="https://github.com/user-attachments/assets/f135d1fe-3675-40aa-ae11-972a24f9035c" />
<img width="1916" height="909" alt="image" src="https://github.com/user-attachments/assets/e70d3c62-b615-42b4-8e23-5bb6cbd07013" />
<img width="1913" height="906" alt="image" src="https://github.com/user-attachments/assets/d6c6c976-bece-4004-9613-6ce636f71e5c" />
<img width="1919" height="913" alt="image" src="https://github.com/user-attachments/assets/0df6c18e-2dfd-4d50-885f-436b11aebd12" />
<img width="1915" height="903" alt="image" src="https://github.com/user-attachments/assets/23150275-d356-4058-aff6-6f883b8b99e8" />

### Core Features
- **Interactive Monastery Map**: Explore Sikkim's beautiful monasteries and spiritual sites
- **Guided Tours**: Connect with certified tour guides for personalized spiritual experiences
- **Booking System**: Reserve visits to monasteries and heritage sites
- **Multilingual Support**: Available in English and Hindi
- **User Reviews & Ratings**: Share experiences and read reviews from other travelers
- **News Integration**: Stay updated with latest Sikkim tourism and monastery news

### E-commerce Features
- **Monastery Merchandise**: Shop for traditional Buddhist and Sikkimese clothing and souvenirs
- **Shopping Cart**: Add items and manage your shopping experience
- **Order Management**: Track orders and view order history
- **Payment Integration**: Secure payment processing

### User Management
- **User Registration & Authentication**: Secure login system with email verification
- **Profile Management**: Upload profile pictures and manage personal information
- **Guide Registration**: Special registration for tour guides
- **Admin Dashboard**: Comprehensive admin panel for platform management

### Interactive Features
- **AI Chatbot**: Get instant assistance and information about heritage sites
- **WhatsApp Integration**: Receive booking confirmations via WhatsApp
- **Automated Messaging**: Scheduled notifications and updates
- **Monastery360 Coins**: Reward system for user engagement and activities

### Content Features
- **Festival Calendar**: Discover Buddhist festivals and celebrations in Sikkim
- **Video Content**: Educational videos about monasteries and spiritual sites
- **Photo Galleries**: Visual exploration of monasteries and spiritual sites
- **Audio Narration**: Guided audio tours for monasteries and spiritual sites

## 🛠️ Technology Stack

### Backend
- **Flask**: Python web framework
- **SQLAlchemy**: Database ORM
- **Flask-Login**: User authentication
- **Flask-WTF**: Form handling and CSRF protection
- **Flask-Babel**: Internationalization support

### Frontend
- **HTML5/CSS3**: Modern responsive design
- **JavaScript**: Interactive user experience
- **Bootstrap**: UI framework for responsive layouts

### External APIs
- **Google Maps API**: Interactive mapping and location services
- **GNews API**: Real-time news integration
- **WhatsApp Business API**: Messaging integration

### Database
- **SQLite**: Development database
- **SQLAlchemy**: Database management and migrations

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Git

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd itihaas
   ```

2. **Navigate to the project directory**
   ```bash
   cd project
   ```

3. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

4. **Activate the virtual environment**
   ```bash
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

5. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

6. **Set up environment variables**
   Create a `.env` file in the project directory with the following variables:
   ```env
   FLASK_APP=main.py
   FLASK_ENV=development
   SECRET_KEY=your-secret-key-here
   EMAIL_USER=your-email@gmail.com
   EMAIL_PASSWORD=your-app-password
   GOOGLE_MAPS_API_KEY=your-google-maps-api-key
   GNEWS_API_KEY=your-gnews-api-key
   ```

7. **Initialize the database**
   ```bash
   python main.py
   ```

8. **Run the application**
   ```bash
   flask run
   ```

The application will be available at `http://localhost:5000`

## 🗂️ Project Structure

```
monastery360/
├── project/
│   ├── main.py                 # Application entry point
│   ├── config.py              # Configuration settings
│   ├── requirements.txt       # Python dependencies
│   ├── models.py             # Database models
│   └── website/
│       ├── __init__.py       # Flask app factory
│       ├── views.py          # Main route handlers
│       ├── auth.py           # Authentication routes
│       ├── merchandise.py    # E-commerce functionality
│       ├── chatbot.py        # AI chatbot integration
│       ├── whatsapp.py       # WhatsApp messaging
│       ├── automated_messaging.py  # Automated notifications
│       ├── models.py         # Database models
│       ├── merchandise_models.py   # E-commerce models
│       ├── static/           # Static files (CSS, JS, images)
│       └── templates/        # HTML templates
└── README.md
```

## 🚀 Key Features Explained

### Interactive Map
- Explore monasteries across Sikkim
- Filter by categories (monasteries, gompas, stupas, temples, etc.)
- Get detailed information about each monastery
- View location coordinates and directions

### Booking System
- Reserve visits to monasteries
- Select preferred dates and times
- Choose number of visitors
- Receive confirmation via email and WhatsApp

### Guide Management
- Certified guides can register on the platform
- Users can browse and book guides
- Guide profiles with experience and specializations
- Rating and review system for guides

### Merchandise Shop
- Traditional Indian clothing and accessories
- Secure shopping cart functionality
- Order tracking and history
- Multiple payment options

### Monastery360 Coins
- Earn coins for various activities
- Redeem coins for discounts and rewards
- Track coin balance and transaction history

## 🔧 Configuration

### Environment Variables
- `SECRET_KEY`: Flask secret key for session management
- `EMAIL_USER`: Gmail address for sending emails
- `EMAIL_PASSWORD`: Gmail App Password (16 characters, no spaces). Enable 2-Step Verification in Gmail, generate an App Password (Mail / Other), and copy it WITHOUT spaces. If you paste with spaces the code sanitizes them, but length must still be 16.
- `GOOGLE_MAPS_API_KEY`: Google Maps API key
- `GNEWS_API_KEY`: GNews API key for news integration
- `SENDGRID_API_KEY` (optional): If set, SendGrid will be tried first for email delivery.
- `GOOGLE_OAUTH_CLIENT_ID`: Google OAuth 2.0 Client ID (do NOT commit).
- `GOOGLE_OAUTH_CLIENT_SECRET`: Google OAuth 2.0 Client Secret (do NOT commit).

### Google OAuth Setup
1. Create credentials in Google Cloud Console (OAuth Client ID: Web application).
2. Authorized redirect URI must include: `http://localhost:5000/login/google/callback` (and your production domain variant).
3. Export environment variables before running:
```bash
export GOOGLE_OAUTH_CLIENT_ID='your-client-id.apps.googleusercontent.com'
export GOOGLE_OAUTH_CLIENT_SECRET='your-client-secret'
```
4. Start app and visit `/login/google` to authenticate.
5. On first login the user is auto-created and marked verified (email trusted via Google).

### Email Delivery Order
1. SendGrid Web API (if `SENDGRID_API_KEY` present) — fastest, preferred
2. Gmail SMTP (port 587 TLS) — legacy fallback
3. Webhook fallback (if configured)
4. Console + log (always prints OTP so user can proceed)

### Email Diagnostics
Use the following endpoints to debug:
- `/check-email-config` basic config snapshot
- `/email-diagnostics` deep connectivity + environment report (DNS, TCP, TLS, env var presence)

If you see `Email configuration missing in async thread`, ensure `EMAIL_USER` and `EMAIL_PASSWORD` are exported BEFORE starting the app.

### Render Deployment (Email & SendGrid)
Set environment variables in Render dashboard (do NOT store secrets in repo):
`EMAIL_USER`, `EMAIL_PASSWORD` (optional if using only SendGrid), `SENDGRID_API_KEY`, `GOOGLE_MAPS_API_KEY`, `GNEWS_API_KEY`, `GOOGLE_OAUTH_CLIENT_ID`, `GOOGLE_OAUTH_CLIENT_SECRET`.

`render.yaml` includes placeholders; you provide the values via Render UI. Once `SENDGRID_API_KEY` is present the app automatically prefers SendGrid API for verification emails.

Test after deploy:
```bash
curl -s https://YOUR-RENDER-DOMAIN/email-test-verbose?email=you@yourdomain.com\&code=123456 | jq
```
Expect: provider `sendgrid` success true.

### Database Configuration
The application uses SQLite by default for development. For production, you can configure other databases like PostgreSQL or MySQL.

## 📱 API Endpoints

### Authentication
- `POST /sign-up`: User registration
- `POST /login`: User login
- `POST /logout`: User logout
- `POST /verify-email`: Email verification

### Tours & Bookings
- `GET /index`: Monastery sites listing
- `POST /book`: Create new booking
- `GET /booking-history`: View booking history
- `POST /guide-signup`: Guide registration

### Merchandise
- `GET /shop`: Product catalog
- `GET /product/<id>`: Product details
- `POST /add-to-cart`: Add to shopping cart
- `POST /checkout`: Process order

### Reviews & Ratings
- `GET /review`: View all reviews
- `POST /api/reviews`: Submit new review

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Team

- **CEO**: Project leadership and strategy
- **CTO**: Technical architecture and development
- **CRO**: Revenue optimization and business development
- **Curator**: Content management and heritage expertise

## 📞 Support

For support and queries:
- Email: itihaasdairy@gmail.com
- Website: [Monastery360 Platform](http://localhost:5000)

## 🔮 Future Enhancements

- Mobile app development
- Virtual reality tours
- Advanced AI recommendations
- Social media integration
- Multi-language support expansion
- Advanced analytics dashboard

---

**Monastery360** - Exploring Sikkim's Spiritual Heritage, One Monastery at a Time 🏔️
