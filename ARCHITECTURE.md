# Architecture & Technical Documentation

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  Smart TV Display (Browser)                  │
│                   http://localhost:8000/display/              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  • Animated Welcome Message                          │   │
│  │  • Client Information Display                        │   │
│  │  • Auto-refresh every 3 seconds                      │   │
│  │  • AJAX API calls to /api/latest-client/            │   │
│  │  • Responsive for any screen size                   │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↑
                    AJAX (3-second interval)
                            ↑
┌─────────────────────────────────────────────────────────────┐
│                    Django Backend                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ URLs (clients/urls.py)                               │   │
│  │  • /form/ → receptionist_form view                  │   │
│  │  • /display/ → display_dashboard view               │   │
│  │  • /list/ → clients_list view                       │   │
│  │  • /api/latest-client/ → get_latest_client API     │   │
│  │  • /api/clients/ → get_clients_json API             │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Views (clients/views.py)                             │   │
│  │  • Handles form submissions                          │   │
│  │  • Processes client data                             │   │
│  │  • Returns JSON for AJAX requests                    │   │
│  │  • Renders HTML templates                            │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Forms (clients/forms.py)                             │   │
│  │  • ClientForm with validation                        │   │
│  │  • Phone number validation                           │   │
│  │  • Name, product, address validation                │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↓
                    Save/Query Data
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    SQLite Database                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Clients Table                                        │   │
│  │ ┌────────────────────────────────────────────────┐  │   │
│  │ │ id    │ names   │ phone   │ product  │ ...   │  │   │
│  │ ├────────────────────────────────────────────────┤  │   │
│  │ │ 1     │ John    │ 555-    │ Property │ ...   │  │   │
│  │ │ 2     │ Sarah   │ 555-    │ Office   │ ...   │  │   │
│  │ │ ...   │ ...     │ ...     │ ...      │ ...   │  │   │
│  │ └────────────────────────────────────────────────┘  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↑
                      Django ORM
                            ↑
┌─────────────────────────────────────────────────────────────┐
│          Receptionist Form (Browser)                         │
│          http://localhost:8000/form/                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  • Client Name Input                                 │   │
│  │  • Phone Number Input                                │   │
│  │  • Product Name Input                                │   │
│  │  • Address/District Input                            │   │
│  │  • Company Selection                                 │   │
│  │  • Form Validation                                   │   │
│  │  • Submit → POST request to /form/                  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow

### Form Submission Flow

```
1. Receptionist fills form at /form/
2. Clicks "Save & Display Client Information"
3. Browser sends POST request with CSRF token
4. Django validates form using ClientForm
5. If valid:
   - Create new Client record
   - Save to SQLite database
   - Show success page with details
   - Auto-redirect to form after 5 seconds
6. TV Display fetches latest via AJAX
7. Update screen with new client info
```

### Live Update Flow

```
1. TV Display loads at /display/
2. JavaScript fetches /api/latest-client/ every 3 seconds
3. API returns JSON with latest client data
4. JavaScript updates HTML with new data
5. CSS animations trigger for visual effect
6. Display shows welcome message with client name
```

## File Structure Explained

### Core Files

**reception_system/settings.py**
- Database configuration (SQLite default)
- Installed apps list
- Static files configuration
- Timezone and language settings

**reception_system/urls.py**
- Main URL routing
- Includes clients app URLs
- Admin panel URLs

**clients/models.py**
- Client database model definition
- All fields: names, phone, product, address, etc.
- Methods for formatted output

**clients/forms.py**
- ClientForm class for data validation
- Phone number regex validation
- Name length validation
- Clean methods for each field

**clients/views.py**
- receptionist_form: Handles form submissions
- display_dashboard: TV display page
- get_latest_client: AJAX API endpoint
- get_clients_json: List API endpoint
- clients_list: Admin list view

**clients/urls.py**
- URL patterns mapping
- Path: View mappings
- Named URL patterns (used in templates)

### Templates

**base.html**
- Base template with navigation
- Bootstrap styling
- Common header/footer
- Extended by all other templates

**receptionist_form.html**
- Client data entry form
- Form validation display
- Recent entries sidebar
- Tips and instructions

**display_dashboard.html**
- Full-screen TV display
- Animated welcome message
- Client information cards
- AJAX JavaScript for auto-updates
- CSS animations and styling

**form_success.html**
- Confirmation page after submission
- Shows entered data
- Auto-redirect to form (5 seconds)
- Links to view TV display

**clients_list.html**
- Admin list of all clients
- Searchable table
- Edit/delete actions
- Statistics

## Database Schema

### Client Model Details

```python
class Client(models.Model):
    # Primary Identifiers
    id: BigAutoField          # Auto-increment primary key
    
    # User Input Fields
    names: CharField(255)     # Client full name (required)
    phone: CharField(20)      # Phone number (required, validated)
    product: CharField(255)   # Product/service name (required)
    address: CharField(255)   # Address/district (required)
    
    # System Fields
    company: CharField        # Fixed: 'buysellorrent'
    message: CharField(500)   # Welcome message template
    
    # Status & Timestamps
    is_displayed: BooleanField    # Currently displayed flag
    time: DateTimeField          # Check-in time (auto-set)
    created_at: DateTimeField    # Record creation (auto-set)
    
    # Methods
    formatted_time()        # Returns HH:MM:SS format
    welcome_message()       # Returns personalized message
```

## API Endpoints

### GET /api/latest-client/

Returns the most recently registered client.

**Response (with client):**
```json
{
  "id": 1,
  "names": "John Doe",
  "phone": "(555) 123-4567",
  "product": "Commercial Property",
  "address": "Downtown Manhattan",
  "time": "14:30:45",
  "message": "Welcome to our company! We're excited to serve you.",
  "company": "BuySellRent",
  "welcome_message": "Welcome John Doe! Welcome to our company! We're excited to serve you.",
  "exists": true
}
```

**Response (no client):**
```json
{
  "exists": false
}
```

### GET /api/clients/?limit=10

Returns list of recent clients.

**Response:**
```json
{
  "clients": [
    {
      "id": 1,
      "names": "John Doe",
      "phone": "(555) 123-4567",
      "product": "Commercial Property",
      "address": "Downtown Manhattan",
      "time": "2024-01-28T14:30:45Z",
      "formatted_time": "14:30:45",
      "company": "BuySellRent"
    },
    ...
  ]
}
```

## Key Features Implementation

### 1. Form Validation

**Location**: `clients/forms.py` - `ClientForm` class

```python
def clean_names(self):
    # Check length, required, characters
    
def clean_phone(self):
    # Remove formatting, validate digits
    
def clean_product(self):
    # Check length, required
    
def clean_address(self):
    # Check length, required
```

### 2. Auto-Refresh Display

**Location**: `clients/templates/clients/display_dashboard.html`

```javascript
// Every 3 seconds
setInterval(updateDisplay, refreshInterval);

function updateDisplay() {
    fetch('/api/latest-client/')
        .then(response => response.json())
        .then(data => updateClientInfo(data))
}
```

### 3. Animations

**CSS Animations Used**:
- `slideInDown`: Logo entrance
- `slideInUp`: Client info entrance  
- `pulse`: Logo pulsing effect
- `fadeIn`: Content fade-in
- `gradientShift`: Background gradient animation
- `blink`: Status indicator

### 4. Responsive Design

Breakpoints:
- `1920px` and up: Full resolution
- `1366px` and down: Medium screens
- `768px` and down: Mobile/tablet

## Security Features

### 1. CSRF Protection
- Django CSRF middleware enabled
- CSRF token in all POST forms
- Token validation on submissions

### 2. Form Validation
- Server-side validation in views
- Phone number format checking
- Field length limits
- Type validation

### 3. Database
- SQL injection prevention (Django ORM)
- Parameterized queries
- No direct SQL in views

### 4. Admin Protection
- Admin login required
- Admin deletion prevention
- Read-only timestamp fields

## Performance Considerations

### Database
- SQLite handles 100+ concurrent users
- Index on creation timestamp
- Simple queries for speed
- Auto-cleanup of old records (optional)

### Frontend
- Bootstrap CDN for fast CSS loading
- Minimal JavaScript
- Efficient AJAX calls (3-second interval)
- CSS animations (hardware accelerated)

### Network
- JSON APIs are lightweight
- No unnecessary data transfer
- Efficient pagination

## Browser Compatibility

| Feature | Chrome | Firefox | Safari | Edge |
|---------|--------|---------|--------|------|
| Forms | ✅ | ✅ | ✅ | ✅ |
| AJAX | ✅ | ✅ | ✅ | ✅ |
| CSS Animations | ✅ | ✅ | ✅ | ✅ |
| Fetch API | ✅ | ✅ | ✅ | ✅ |
| ES6 JavaScript | ✅ | ✅ | ✅ | ✅ |

## Scalability Path

### Current (SQLite)
- Suitable for single location
- Up to 100 concurrent users
- Simple setup, zero configuration

### Growing (MySQL/PostgreSQL)
- Replace SQLite database
- Multiple locations support
- Better performance

### Advanced (Django Channels)
- WebSocket instead of polling
- Real-time updates
- Better resource usage

## Common Customizations

### Change Refresh Interval
File: `display_dashboard.html`
```javascript
const refreshInterval = 3000; // Change to 5000 for 5 seconds
```

### Modify Welcome Message
File: `models.py`
```python
message = models.CharField(
    default="Your new message here"
)
```

### Add Custom Styling
File: `base.html`
Modify CSS color variables:
```css
--primary-color: #2c3e50;
--success-color: #27ae60;
```

## Troubleshooting Guide

### Display Not Updating
1. Check browser console (F12)
2. Verify server is running
3. Check API endpoint: `/api/latest-client/`
4. Increase refresh interval for testing

### Form Not Submitting
1. Check form validation errors
2. Verify CSRF token present
3. Check server logs
4. Test with admin panel

### Database Errors
1. Verify SQLite file exists: `db.sqlite3`
2. Check file permissions
3. Run migrations: `migrate`
4. Backup and recreate if corrupted

## Deployment Checklist

- [ ] Change `DEBUG = False`
- [ ] Update `ALLOWED_HOSTS`
- [ ] Set strong admin password
- [ ] Configure database (MySQL/PostgreSQL)
- [ ] Set up static files serving
- [ ] Enable HTTPS/SSL
- [ ] Regular database backups
- [ ] Monitor server logs
- [ ] Set up error logging
- [ ] Configure CORS if needed

---

**Version**: 1.0  
**Last Updated**: January 28, 2026  
**Status**: ✅ Production Ready
