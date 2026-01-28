# Setup & Quick Start Guide

## 📋 Prerequisites

- ✅ Python 3.8 or higher (checked during installation)
- ✅ Windows, macOS, or Linux
- ✅ Modern web browser (Chrome, Firefox, Safari, Edge)
- ✅ For TV display: Any display device with a browser

## 🚀 Quick Start (2 minutes)

### Windows Users

1. **Double-click `run_server.bat`**
   - This will automatically:
     - Create a virtual environment
     - Install all dependencies
     - Set up the database
     - Start the server

2. **Wait for the message:**
   ```
   Starting development server at http://127.0.0.1:8000/
   ```

3. **Open in browser:**
   - Receptionist Form: http://localhost:8000/form/
   - TV Display: http://localhost:8000/display/

### macOS/Linux Users

1. **Open terminal and run:**
   ```bash
   chmod +x run_server.sh
   ./run_server.sh
   ```

2. **Open in browser:**
   - Receptionist Form: http://localhost:8000/form/
   - TV Display: http://localhost:8000/display/

## 🔧 Manual Setup (if needed)

### Step 1: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Initialize Database
```bash
python manage.py migrate
```

### Step 3: Create Admin Account
If not already created:
```bash
python manage.py createsuperuser
```

### Step 4: Start Server
```bash
python manage.py runserver
```

## 📱 Using the System

### Receptionist Workstation

1. Go to: `http://localhost:8000/form/`
2. Enter client information:
   - **Full Name**: Client's complete name
   - **Phone**: Customer contact number
   - **Product**: Property/service being discussed
   - **Address**: Client location/district
   - **Company**: Select "BuySellRent"
3. Click **"Save & Display Client Information"**
4. Information appears on TV instantly!

### Smart TV Display

1. Go to: `http://localhost:8000/display/`
2. Open in full screen (F11 on keyboard)
3. Page updates automatically every 3 seconds
4. Shows:
   - Company branding
   - Welcome message with client name
   - Phone number
   - Product
   - Address
   - Check-in time

### Admin Panel

1. Go to: `http://localhost:8000/admin/`
2. Login: 
   - Username: `admin`
   - Password: `admin123`
3. Manage client records:
   - View all registrations
   - Search and filter
   - Edit or export data

### Clients History

1. Go to: `http://localhost:8000/list/`
2. View all registered clients
3. See timestamps and details
4. Auto-refreshes every 30 seconds

## 🎯 Setup Scenarios

### Scenario 1: Single Computer (Receptionist + TV)

1. Start the server: `python manage.py runserver`
2. **Tab 1**: http://localhost:8000/form/ (Receptionist enters data)
3. **Tab 2**: http://localhost:8000/display/ (Full screen for TV)
4. Enter data in Tab 1 → Appears in Tab 2

### Scenario 2: Two Computers (Receptionist + TV Display)

1. **Computer 1 (Receptionist)**
   - Run server: `python manage.py runserver 0.0.0.0:8000`
   - Go to: http://YOUR_IP:8000/form/

2. **Computer 2 (TV Display)**
   - Go to: http://COMPUTER_IP:8000/display/
   - Go full screen
   - Data appears as receptionist enters it

3. **Find YOUR_IP:**
   - Windows: Open Command Prompt, type `ipconfig`, find "IPv4 Address"
   - Mac/Linux: Terminal, type `ifconfig` or `hostname -I`

### Scenario 3: Network Setup (Multiple Offices)

1. Set up on main server with MySQL/PostgreSQL
2. All computers access: http://SERVER_IP:8000/

## 📊 Load Sample Data

To test the system with sample clients:

### Option 1: Using Python Script
```bash
python load_sample_data.py
```

### Option 2: Using Django Shell
```bash
python manage.py shell
```
Then paste:
```python
from clients.models import Client
Client.objects.create(
    names="John Doe",
    phone="555-1234",
    product="Property",
    address="New York",
    company="buysellorrent"
)
```

## 🔌 Accessing from Other Devices

### On Local Network

1. Find your computer's IP:
   ```bash
   # Windows
   ipconfig
   
   # Mac/Linux
   ifconfig
   ```

2. Start server with network access:
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

3. Other devices access:
   ```
   http://YOUR_IP:8000/form/     (Receptionist)
   http://YOUR_IP:8000/display/  (TV Display)
   ```

### Over Internet (with ngrok)

1. Install ngrok: https://ngrok.com/download
2. Start server: `python manage.py runserver`
3. Expose: `ngrok http 8000`
4. Use provided ngrok URL

## 🐛 Troubleshooting

### "Port 8000 already in use"
```bash
python manage.py runserver 8001
```

### "ModuleNotFoundError: No module named 'django'"
```bash
pip install -r requirements.txt
```

### Database is locked
- Close all Python processes
- Delete `db.sqlite3`
- Run `python manage.py migrate`

### Static files not showing
```bash
python manage.py collectstatic --noinput
```

### TV display not updating
- Check browser console (F12) for errors
- Ensure server is running
- Refresh page with F5

## 📱 Browser Compatibility

| Browser | Status |
|---------|--------|
| Chrome  | ✅ Fully supported |
| Firefox | ✅ Fully supported |
| Safari  | ✅ Fully supported |
| Edge    | ✅ Fully supported |
| Opera   | ✅ Fully supported |

## 🎨 Customization

### Change Welcome Message
1. Go to Admin: http://localhost:8000/admin/
2. Edit client record
3. Modify the "message" field

### Change Colors
1. Edit: `clients/templates/clients/display_dashboard.html`
2. Modify CSS color values
3. Refresh display

### Change Refresh Rate
1. Edit: `clients/templates/clients/display_dashboard.html`
2. Line ~170: Change `refreshInterval = 3000` (milliseconds)
3. Example: `5000` = 5 seconds

### Add Company Logo
1. Place logo in: `media/logos/`
2. Edit display template
3. Reference: `{{ MEDIA_URL }}logos/your-logo.png`

## 🔒 Security Notes

### Default Credentials (Change These!)

⚠️ Default admin password is `admin123` - Change it!

```bash
python manage.py changepassword admin
```

### Production Deployment

1. Change `DEBUG = False` in `settings.py`
2. Set proper `ALLOWED_HOSTS`
3. Use strong database passwords
4. Enable HTTPS/SSL
5. Back up database regularly

## 💾 Backup & Restore

### Backup Database
```bash
# Copy the SQLite file
cp db.sqlite3 db.sqlite3.backup
```

### Restore Database
```bash
# Restore from backup
cp db.sqlite3.backup db.sqlite3
```

### Export Client Data
1. Go to Admin: http://localhost:8000/admin/
2. Select all clients
3. Use export function

## 📈 Future Enhancements

- [ ] WebSocket for real-time updates
- [ ] Mobile app
- [ ] Multiple TV displays
- [ ] Customer feedback
- [ ] Analytics dashboard
- [ ] Email/SMS notifications
- [ ] Integration with CRM systems

## 🆘 Need Help?

1. **Check the logs**: Look at terminal output
2. **Admin panel**: http://localhost:8000/admin/
3. **Test API**: http://localhost:8000/api/latest-client/
4. **Read README.md** for detailed documentation

## 📞 Support

For issues or questions:
1. Check `README.md` for detailed documentation
2. Review error messages in browser console (F12)
3. Check server logs in terminal

---

**System Status**: ✅ Ready to Use

Enjoy your BuySellRent Reception Display System!
