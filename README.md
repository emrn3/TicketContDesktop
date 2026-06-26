# 🎭 Ticket Management System

A desktop application designed to simplify theatre and event ticket management by replacing manual seat tracking with a fast, cloud-based system.

## 📖 About

Managing ticket sales with paper seating charts or spreadsheets can quickly become confusing, especially during busy events. **Ticket Management System** provides a simple and intuitive interface that allows organizers to manage seat availability in real time.

Each performance (game/show) has its own seating map. Seats are displayed as color-coded buttons:

* 🟢 **Green** – Available
* 🔴 **Red** – Sold

When a ticket is sold, the organizer enters the customer's information, payment method, and optional notes. The application instantly updates the seat status and stores all information in **Google Sheets**, making the data accessible from anywhere.

The application also allows administrators to create new performances or remove existing ones without modifying the source code.

---

## ✨ Features

* 🎟️ Interactive seat map
* 🟢 Real-time seat availability
* 🔴 One-click ticket sales and cancellations
* ☁️ Cloud synchronization with Google Sheets
* 👤 Customer information storage
* 💳 Payment method tracking
* 📝 Additional notes for each ticket
* 💡 Hover tooltips displaying ticket details
* ➕ Add new performances directly from the application
* 🗑️ Remove performances with a single click
* 🔐 Administrator login system
* 🎨 Modern desktop interface built with CustomTkinter

---

## 🛠️ Technologies Used

* Python
* CustomTkinter
* Google Sheets API
* gspread
* Google OAuth2
* Tkinter

---

## 📦 Installation

Clone the repository:

```bash
git clone https://github.com/yourusername/ticket-management-system.git
cd ticket-management-system
```

Install the required packages:

```bash
pip install customtkinter gspread google-auth
```

Configure your Google Service Account credentials:

* Add your service account JSON file.
* Update the following variables in the source code:

  * `SERVICE_ACCOUNT_FILE`
  * `SHEET_ID`
  * `SHEET_NAME`

Run the application:

```bash
python main.py
```

---

## 🎮 How It Works

1. Log in using administrator credentials.
2. Select a performance from the list.
3. Display the seating layout.
4. Click a green seat to sell a ticket.
5. Enter:

   * Customer name
   * Payment method
   * Additional notes (optional)
6. The seat immediately changes from **green** to **red**.
7. Ticket information is automatically saved to Google Sheets.
8. Clicking a sold seat allows the sale to be cancelled, making the seat available again.

---

## ☁️ Google Sheets Integration

Each performance is represented by its own column in Google Sheets.

Every seat stores:

* Customer Name
* Payment Method
* Additional Notes

This allows multiple administrators to access and manage ticket sales from a shared cloud-based database.

---

## 📂 Project Structure

```
Ticket-Management-System/
│
├── main.py
├── service_account.json
├── requirements.txt
└── README.md
```

---

## 🚀 Future Improvements

* Multi-user authentication
* QR code ticket generation
* Ticket printing
* Sales analytics dashboard
* Export reports to PDF and Excel
* Search and filter sold tickets
* Automatic seat reservation timeout
* Dark mode support

---

## 📄 License

This project is released under the MIT License.

---

### Why This Project?

The goal of this project is to eliminate the confusion of traditional ticket management by providing a fast, reliable, and cloud-connected desktop application. It reduces human error, simplifies seat tracking, and enables event organizers to manage ticket sales efficiently from a single interface.
