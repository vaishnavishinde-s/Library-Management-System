# 📚 Library Management System

A Python-based **Library Management System** that uses **MongoDB** as the database to efficiently manage books, members, and library transactions. The system supports complete CRUD operations, book issue/return management, aggregation reports, indexing for performance, and transaction handling.

---

## 🚀 Features

- 📖 Add, update, search, and delete books
- 👤 Register and manage library members
- 🔄 Issue and return books
- 💰 Automatic overdue fine calculation
- 📊 Aggregation reports and statistics
- 🔍 Search books by title, author, or ISBN
- 📚 Category-wise statistics
- ⭐ Most popular books report
- 👥 Active members report
- 📅 Member transaction history
- ⚡ MongoDB indexing for faster queries
- 🔒 Transaction support for data consistency

---

## 🛠️ Technologies Used

- Python 3.x
- MongoDB
- PyMongo
- BSON
- Datetime Module

---

## 📂 Project Structure

```
Library-Management-System/
│
├── library_management.py
├── README.md
├── LICENSE
└── requirements.txt
```

---

## 📋 Prerequisites

Before running this project, ensure you have:

- Python 3.8 or higher
- MongoDB Community Server installed
- MongoDB service running
- pip package manager

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/library-management-system.git
```

### 2. Navigate to the Project Folder

```bash
cd library-management-system
```

### 3. Install Dependencies

```bash
pip install pymongo
```

or

```bash
pip install -r requirements.txt
```

### 4. Start MongoDB

Linux

```bash
sudo systemctl start mongod
```

Windows

```bash
net start MongoDB
```

---

## ▶️ Run the Project

```bash
python library_management.py
```

The demo function will automatically:

- Create collections
- Create indexes
- Add sample books
- Register members
- Issue books
- Return books
- Display reports

---

## 🗄️ Database Collections

The project uses the following MongoDB collections:

- Books
- Members
- Transactions
- Categories

---

## 📚 CRUD Operations

### Books

- Add Book
- Search Book
- Update Book
- Delete Book
- Display All Books

### Members

- Register Member
- View Members
- Update Member
- Deactivate Member

---

## 🔄 Library Transactions

- Book Issue
- Book Return
- Due Date Tracking
- Fine Calculation
- Inventory Update
- Member Book Count Update

---

## 📈 Reports & Aggregation

The system provides several reports using MongoDB Aggregation Framework.

- Most Popular Books
- Active Members
- Overdue Books
- Category Statistics
- Member Transaction History

---

## 🔍 MongoDB Features Used

- CRUD Operations
- Aggregation Pipeline
- Indexing
- Transactions
- Lookups (Joins)
- Sorting
- Projection
- Grouping

---

## 📊 Sample Output

```
✓ Indexes created successfully

LIBRARY MANAGEMENT SYSTEM

1. Adding Books
2. Registering Members
3. Displaying Books
4. Issuing Books
5. Returning Books
6. Aggregation Reports

Demo Completed Successfully
```

---

## 💡 Future Enhancements

- GUI using Tkinter or PyQt
- Flask/Django Web Version
- JWT Authentication
- QR Code Based Book Issue
- Barcode Scanner Integration
- Email Notifications
- Book Reservation System
- Admin Dashboard
- REST API
- Docker Support

---

## 📖 Learning Outcomes

This project demonstrates:

- Python Programming
- Object-Oriented Programming
- MongoDB Database Design
- Database Transactions
- CRUD Operations
- Aggregation Framework
- Data Validation
- Performance Optimization using Indexes
- Backend Development Concepts

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository

2. Create your feature branch

```bash
git checkout -b feature-name
```

3. Commit your changes

```bash
git commit -m "Added new feature"
```

4. Push to GitHub

```bash
git push origin feature-name
```

5. Open a Pull Request

---

## 👩‍💻 Author

**Vaishnavi Shinde**

- Computer Engineering Student
- Python Developer
- Web Developer
- Aspiring Data Scientist

**GitHub:** https://github.com/yourusername

**LinkedIn:** https://linkedin.com/in/yourprofile

---

## ⭐ Show Your Support

If you found this project useful, please consider giving it a ⭐ on GitHub.

It helps others discover the project and motivates further development.

---

## 📄 License

This project is licensed under the MIT License.

See the LICENSE file for more information.
