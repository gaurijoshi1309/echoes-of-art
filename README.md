# Echoes Of Art - Art Gallery Website

A beautiful, modern art gallery website built with Flask that allows artists to showcase and sell their artwork online.

## Features

### 🎨 For Artists
- **Secure Registration & Login** with password hashing
- **Artist Dashboard** with sales statistics and artwork management
- **Upload Artworks** with detailed information (title, description, price, category, medium, dimensions, year)
- **Profile Management** with bio, location, website, and contact information
- **Session Management** with automatic logout and remember me functionality

### 🖼️ For Art Lovers
- **Beautiful Gallery** with search and category filtering
- **Artwork Details** with artist information and related pieces
- **Secure Purchase System** with buyer information collection
- **Responsive Design** that works on all devices
- **Modern UI/UX** with smooth animations and glass morphism effects

### 🛠️ Technical Features
- **Enhanced Database Schema** with comprehensive artist and artwork data
- **Image Upload & Management** with secure file handling
- **Form Validation** with client-side and server-side validation
- **Error Handling** with custom 404 and 500 pages
- **Security Features** including CSRF protection and secure sessions
- **Modern CSS** with custom animations, gradients, and responsive design

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Icons**: Font Awesome 6
- **Fonts**: Google Fonts (Playfair Display, Inter)
- **Security**: Werkzeug password hashing, secure sessions

## Installation

### Prerequisites
- Python 3.8+
- MySQL Server
- pip (Python package manager)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd echoes-of-art
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up MySQL Database**
   - Create a MySQL database named `art_gallery`
   - Import the database schema:
   ```bash
   mysql -u root -p art_gallery < art_gallery.sql
   ```

5. **Configure Database Connection**
   - Update the database connection settings in `app.py`:
   ```python
   db = MySQLdb.connect(host="localhost", user="your_username", passwd="your_password", db="art_gallery")
   ```

6. **Create Upload Directory**
   ```bash
   mkdir -p static/uploads
   ```

7. **Run the Application**
   ```bash
   python app.py
   ```

8. **Access the Website**
   - Open your browser and go to `http://localhost:5000`

## Database Schema

### Artists Table
- `artist_id` (Primary Key)
- `name`, `email`, `password`
- `bio`, `profile_image`, `phone`, `location`, `website`
- `social_media` (JSON), `created_at`, `updated_at`

### Art Table
- `art_id` (Primary Key)
- `artist_id` (Foreign Key)
- `title`, `description`, `price`, `image_url`
- `category`, `medium`, `dimensions`, `year_created`
- `is_available`, `featured`, `created_at`, `updated_at`

### Purchases Table
- `purchase_id` (Primary Key)
- `artist_id`, `art_id` (Foreign Keys)
- `buyer_name`, `buyer_email`, `buyer_phone`, `buyer_address`
- `purchase_date`, `status`

## File Structure

```
echoes-of-art/
├── app.py                 # Main Flask application
├── art_gallery.sql        # Database schema and sample data
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── static/
│   ├── css/
│   │   └── custom.css    # Custom CSS styles
│   ├── images/           # Sample images
│   └── uploads/          # User uploaded artwork images
└── templates/
    ├── base.html         # Base template with navigation
    ├── index.html        # Homepage
    ├── gallery.html      # Art gallery with filtering
    ├── login.html        # Artist login
    ├── signup.html       # Artist registration
    ├── dashboard.html    # Artist dashboard
    ├── profile.html      # Artist profile management
    ├── upload_art.html   # Artwork upload form
    ├── purchase.html     # Purchase form
    ├── purchase_success.html # Purchase confirmation
    ├── 404.html          # 404 error page
    └── 500.html          # 500 error page
```

## Usage

### For Artists
1. **Sign Up**: Create an artist account with your details
2. **Login**: Access your dashboard with secure authentication
3. **Upload Art**: Add your artworks with detailed information
4. **Manage Profile**: Update your bio, contact info, and portfolio
5. **Track Sales**: View statistics and manage your artwork collection

### For Buyers
1. **Browse Gallery**: Explore artworks with search and filtering
2. **View Details**: See artwork information and artist profiles
3. **Purchase**: Submit purchase requests with your contact details
4. **Contact**: Artists will reach out to arrange payment and delivery

## Security Features

- **Password Hashing**: Secure password storage using Werkzeug
- **Session Management**: Secure sessions with timeout and remember me
- **File Upload Security**: Validated file types and secure filename generation
- **Form Validation**: Client-side and server-side validation
- **SQL Injection Protection**: Parameterized queries
- **CSRF Protection**: Built-in Flask security features

## Customization

### Styling
- Modify `static/css/custom.css` for custom styles
- Update CSS variables in `templates/base.html` for color schemes
- Add new animations and effects as needed

### Features
- Add payment gateway integration
- Implement email notifications
- Add artwork reviews and ratings
- Create artist verification system
- Add social media integration

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support or questions, please contact:
- Email: support@echoesofart.com
- GitHub Issues: [Create an issue](https://github.com/your-repo/issues)

## Acknowledgments

- Bootstrap 5 for responsive design
- Font Awesome for icons
- Google Fonts for typography
- Flask community for excellent documentation
- All the artists who inspire creativity

---

**Echoes Of Art** - Where creativity meets passion, and every piece tells a unique story.