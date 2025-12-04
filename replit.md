# Atlantic Wizard - Luxury Menswear E-Commerce Website

## Overview
Atlantic Wizard is a luxury menswear e-commerce website built with Python Flask, SQLite, and Bootstrap 5. It features a modern 2025 luxury aesthetic with rose-gold accents and deep charcoal backgrounds, guest checkout with PayU India payment gateway integration, and a comprehensive admin panel for product/order management.

## Project Structure
```
/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── instance/site.db        # SQLite database (auto-created)
├── static/
│   └── css/style.css       # Custom luxury styling (2025 modern theme)
├── templates/
│   ├── base.html           # Base template with navbar/footer
│   ├── landing.html        # Homepage with full-screen hero + featured products
│   ├── products.html       # Products grid (max 6)
│   ├── product_detail.html # Single product view with breadcrumb
│   ├── checkout.html       # Guest checkout form (two-column layout)
│   ├── payu_redirect.html  # PayU payment gateway redirect
│   ├── terms.html          # Terms of Service
│   ├── policy.html         # Privacy Policy
│   ├── admin_login.html    # Admin login page with crown icon
│   ├── admin_panel.html    # Admin dashboard with stats cards
│   ├── add_product.html    # Add new product form (URL-based images)
│   └── edit_product.html   # Edit product form (URL-based images)
└── replit.md               # This file
```

## Design System (2025 Luxury Theme)

### Colors
- **Background**: Deep charcoal `#0c0c0c`
- **Rose Gold Accent**: `#b89a6f` (primary accent color)
- **Amber Glow**: `#ffb84d` (hover states, highlights)
- **Text Colors**: 
  - Primary: `#ffffff`
  - Secondary: `rgba(255, 255, 255, 0.7)`
  - Muted: `rgba(255, 255, 255, 0.5)`

### Typography
- **Headings**: Playfair Display (serif, elegant)
- **Body**: Inter (sans-serif, modern, readable)

### Image System
- Products use full image URLs (e.g., Unsplash, Imgur, or any public image URL)
- No local file uploads - simplifies hosting and allows better quality images
- Admin can paste any valid image URL when adding/editing products

## Key Features
- **Customer Features**: Browse products, view details, guest checkout, PayU payment
- **Admin Features**: Add/Edit/Delete products with URL-based images, view all orders, dashboard with stats cards
- **Design**: Modern 2025 luxury theme with rose-gold accents, floating label forms, responsive tables, crown iconography

## Routes
| Route | Description |
|-------|-------------|
| `/` | Landing page with hero and featured products |
| `/products` | All products grid (max 6 displayed) |
| `/product/<id>` | Product detail page |
| `/checkout/<product_id>` | Guest checkout form |
| `/payment_success` | PayU success callback |
| `/payment_failure` | PayU failure callback |
| `/terms` | Terms of Service |
| `/policy` | Privacy Policy |
| `/admin` | Admin login |
| `/admin/panel` | Admin dashboard |
| `/admin/product/add` | Add product form |
| `/admin/product/edit/<id>` | Edit product form |
| `/admin/product/delete/<id>` | Delete product |
| `/admin/logout` | Admin logout |

## Environment Variables
- `SESSION_SECRET` - Flask session secret key
- `PAYU_MERCHANT_KEY` - PayU merchant key (default: test key)
- `PAYU_MERCHANT_SALT` - PayU merchant salt (default: test salt)
- `PAYU_MODE` - PayU mode: TEST or LIVE
- `BASE_URL` - Base URL for payment callbacks

## Admin Access
- URL: `/admin`
- Password: `vejHwjb7282#@`

## Database
- SQLite database file: `instance/site.db`
- Auto-creates tables on first run
- Seeds 6 products with Unsplash image URLs if database is empty

## Replit Environment Setup
This project is configured to run on Replit with the following setup:
- **Python Version**: Python 3.11
- **Dependencies**: Installed via requirements.txt (Flask, Flask-SQLAlchemy, Werkzeug, gunicorn)
- **Workflow**: Flask Application running on port 5000 with host 0.0.0.0
- **Deployment**: Configured for autoscale deployment using gunicorn
- **Database**: SQLite database auto-created on first run with seeded products

To run in Replit:
1. The workflow "Flask Application" starts automatically
2. Access the webview preview to see the site
3. Database and products are created automatically on first run

## Adding Products
1. Go to `/admin` and log in with the admin password
2. Click "Add New Product"
3. Enter product name, description, price
4. Paste a full image URL (e.g., from Unsplash, Imgur, or any public source)
5. Click "Add Product"

### Recommended Image Sources
- **Unsplash**: `https://images.unsplash.com/photo-ID?w=800&q=80&fit=crop`
- **Imgur**: Direct image links
- Any publicly accessible image URL

## Deployment on EC2 Ubuntu

**Domain**: https://atlanticweizard.dpdns.org/

See `DEPLOYMENT_GUIDE.md` for complete step-by-step instructions including:
- EC2 instance setup
- Gunicorn + Nginx configuration
- SSL certificate installation
- Systemd service for auto-restart
- Troubleshooting guide

## Development
Run locally with: `python app.py`
Access at: http://localhost:5000

## PayU Integration
- Test mode enabled by default
- To switch to live: Set `PAYU_MODE=LIVE` and update merchant credentials
- Test cards work in TEST mode

## Recent Changes
- December 2024: Initial project setup with all features
- December 2024: Fixed admin panel refresh loop - added session permanence and proper redirect handling
- December 4, 2024: Complete 2025 luxury redesign:
  - New color scheme: deep charcoal (#0c0c0c) + rose-gold (#b89a6f)
  - New typography: Playfair Display headings + Inter body text
  - Migrated from file-based to URL-based product images
  - Full-screen hero section on landing page
  - Enhanced admin dashboard with stats cards
  - Modern floating label forms
  - Breadcrumb navigation on product pages
  - Crown iconography throughout admin interface
  - Font Awesome 6 icons
