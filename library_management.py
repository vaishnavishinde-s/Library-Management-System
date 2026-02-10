from pymongo import MongoClient, ASCENDING, DESCENDING
from datetime import datetime, timedelta
from bson.objectid import ObjectId
import json

class LibraryManagementSystem:
    def __init__(self, connection_string="mongodb://localhost:27017/"):
        """Initialize MongoDB connection"""
        self.client = MongoClient(connection_string)
        self.db = self.client['library_db']
        
        # Collections
        self.books = self.db['books']
        self.members = self.db['members']
        self.transactions = self.db['transactions']
        self.categories = self.db['categories']
        
        # Create indexes for better performance
        self.create_indexes()
    
    def create_indexes(self):
        """Create indexes on frequently queried fields"""
        # Books collection indexes
        self.books.create_index([("isbn", ASCENDING)], unique=True)
        self.books.create_index([("title", ASCENDING)])
        self.books.create_index([("author", ASCENDING)])
        self.books.create_index([("category", ASCENDING)])
        
        # Members collection indexes
        self.members.create_index([("email", ASCENDING)], unique=True)
        self.members.create_index([("member_id", ASCENDING)], unique=True)
        
        # Transactions collection indexes
        self.transactions.create_index([("member_id", ASCENDING)])
        self.transactions.create_index([("book_id", ASCENDING)])
        self.transactions.create_index([("issue_date", DESCENDING)])
        
        print("✓ Indexes created successfully")
    
    # ==================== CRUD OPERATIONS ====================
    
    # CREATE Operations
    def add_book(self, isbn, title, author, category, quantity, publisher, year):
        """Add a new book to the library"""
        book = {
            "isbn": isbn,
            "title": title,
            "author": author,
            "category": category,
            "quantity": quantity,
            "available": quantity,
            "publisher": publisher,
            "publication_year": year,
            "created_at": datetime.now()
        }
        result = self.books.insert_one(book)
        print(f"✓ Book added with ID: {result.inserted_id}")
        return result.inserted_id
    
    def register_member(self, name, email, phone, address):
        """Register a new library member"""
        member_count = self.members.count_documents({})
        member = {
            "member_id": f"MEM{member_count + 1:04d}",
            "name": name,
            "email": email,
            "phone": phone,
            "address": address,
            "membership_date": datetime.now(),
            "status": "active",
            "books_issued": 0
        }
        result = self.members.insert_one(member)
        print(f"✓ Member registered: {member['member_id']}")
        return result.inserted_id
    
    # READ Operations
    def search_books(self, query, field="title"):
        """Search books by title, author, or ISBN"""
        search_filter = {field: {"$regex": query, "$options": "i"}}
        books = list(self.books.find(search_filter))
        return books
    
    def get_book_by_isbn(self, isbn):
        """Get book details by ISBN"""
        return self.books.find_one({"isbn": isbn})
    
    def get_member_by_id(self, member_id):
        """Get member details by member ID"""
        return self.members.find_one({"member_id": member_id})
    
    def get_all_books(self, limit=50):
        """Get all books with pagination"""
        return list(self.books.find().limit(limit))
    
    def get_all_members(self, limit=50):
        """Get all members with pagination"""
        return list(self.members.find().limit(limit))
    
    # UPDATE Operations
    def update_book(self, isbn, update_fields):
        """Update book information"""
        result = self.books.update_one(
            {"isbn": isbn},
            {"$set": update_fields}
        )
        if result.modified_count > 0:
            print(f"✓ Book updated successfully")
        return result.modified_count
    
    def update_member(self, member_id, update_fields):
        """Update member information"""
        result = self.members.update_one(
            {"member_id": member_id},
            {"$set": update_fields}
        )
        if result.modified_count > 0:
            print(f"✓ Member updated successfully")
        return result.modified_count
    
    # DELETE Operations
    def delete_book(self, isbn):
        """Delete a book from library"""
        result = self.books.delete_one({"isbn": isbn})
        if result.deleted_count > 0:
            print(f"✓ Book deleted successfully")
        return result.deleted_count
    
    def delete_member(self, member_id):
        """Delete a member (soft delete by changing status)"""
        result = self.members.update_one(
            {"member_id": member_id},
            {"$set": {"status": "inactive"}}
        )
        if result.modified_count > 0:
            print(f"✓ Member deactivated successfully")
        return result.modified_count
    
    # ==================== TRANSACTION OPERATIONS ====================
    
    def issue_book(self, member_id, isbn):
        """Issue a book to a member"""
        # Check if book is available
        book = self.books.find_one({"isbn": isbn})
        if not book or book['available'] <= 0:
            print("✗ Book not available")
            return None
        
        # Check member exists and is active
        member = self.members.find_one({"member_id": member_id})
        if not member or member['status'] != 'active':
            print("✗ Invalid or inactive member")
            return None
        
        # Check if member has already issued this book
        existing = self.transactions.find_one({
            "member_id": member_id,
            "isbn": isbn,
            "status": "issued"
        })
        if existing:
            print("✗ Member has already issued this book")
            return None
        
        # Create transaction
        transaction = {
            "member_id": member_id,
            "book_id": book['_id'],
            "isbn": isbn,
            "issue_date": datetime.now(),
            "due_date": datetime.now() + timedelta(days=14),
            "return_date": None,
            "status": "issued",
            "fine": 0
        }
        
        # Use transaction for atomicity
        with self.client.start_session() as session:
            with session.start_transaction():
                # Insert transaction
                result = self.transactions.insert_one(transaction, session=session)
                
                # Update book availability
                self.books.update_one(
                    {"isbn": isbn},
                    {"$inc": {"available": -1}},
                    session=session
                )
                
                # Update member's issued count
                self.members.update_one(
                    {"member_id": member_id},
                    {"$inc": {"books_issued": 1}},
                    session=session
                )
        
        print(f"✓ Book issued successfully. Due date: {transaction['due_date'].date()}")
        return result.inserted_id
    
    def return_book(self, member_id, isbn):
        """Return a book"""
        # Find the transaction
        transaction = self.transactions.find_one({
            "member_id": member_id,
            "isbn": isbn,
            "status": "issued"
        })
        
        if not transaction:
            print("✗ No active issue found for this book")
            return None
        
        # Calculate fine if overdue
        return_date = datetime.now()
        fine = 0
        if return_date > transaction['due_date']:
            days_overdue = (return_date - transaction['due_date']).days
            fine = days_overdue * 5  # $5 per day
        
        # Use transaction for atomicity
        with self.client.start_session() as session:
            with session.start_transaction():
                # Update transaction
                self.transactions.update_one(
                    {"_id": transaction['_id']},
                    {
                        "$set": {
                            "return_date": return_date,
                            "status": "returned",
                            "fine": fine
                        }
                    },
                    session=session
                )
                
                # Update book availability
                self.books.update_one(
                    {"isbn": isbn},
                    {"$inc": {"available": 1}},
                    session=session
                )
                
                # Update member's issued count
                self.members.update_one(
                    {"member_id": member_id},
                    {"$inc": {"books_issued": -1}},
                    session=session
                )
        
        if fine > 0:
            print(f"✓ Book returned. Fine: ${fine}")
        else:
            print(f"✓ Book returned successfully")
        return fine
    
    # ==================== AGGREGATION & REPORTING ====================
    
    def get_popular_books(self, limit=10):
        """Get most issued books using aggregation"""
        pipeline = [
            {"$match": {"status": "returned"}},
            {"$group": {
                "_id": "$isbn",
                "issue_count": {"$sum": 1}
            }},
            {"$sort": {"issue_count": -1}},
            {"$limit": limit},
            {"$lookup": {
                "from": "books",
                "localField": "_id",
                "foreignField": "isbn",
                "as": "book_details"
            }},
            {"$unwind": "$book_details"},
            {"$project": {
                "isbn": "$_id",
                "title": "$book_details.title",
                "author": "$book_details.author",
                "issue_count": 1,
                "_id": 0
            }}
        ]
        return list(self.transactions.aggregate(pipeline))
    
    def get_active_members(self):
        """Get members with currently issued books"""
        pipeline = [
            {"$match": {"status": "active", "books_issued": {"$gt": 0}}},
            {"$project": {
                "member_id": 1,
                "name": 1,
                "email": 1,
                "books_issued": 1
            }}
        ]
        return list(self.members.aggregate(pipeline))
    
    def get_overdue_books(self):
        """Get list of overdue books"""
        pipeline = [
            {"$match": {
                "status": "issued",
                "due_date": {"$lt": datetime.now()}
            }},
            {"$lookup": {
                "from": "books",
                "localField": "book_id",
                "foreignField": "_id",
                "as": "book_info"
            }},
            {"$lookup": {
                "from": "members",
                "localField": "member_id",
                "foreignField": "member_id",
                "as": "member_info"
            }},
            {"$unwind": "$book_info"},
            {"$unwind": "$member_info"},
            {"$project": {
                "member_name": "$member_info.name",
                "member_id": 1,
                "book_title": "$book_info.title",
                "isbn": 1,
                "due_date": 1,
                "days_overdue": {
                    "$divide": [
                        {"$subtract": [datetime.now(), "$due_date"]},
                        86400000  # milliseconds in a day
                    ]
                }
            }}
        ]
        return list(self.transactions.aggregate(pipeline))
    
    def get_category_statistics(self):
        """Get book statistics by category"""
        pipeline = [
            {"$group": {
                "_id": "$category",
                "total_books": {"$sum": "$quantity"},
                "available_books": {"$sum": "$available"},
                "unique_titles": {"$sum": 1}
            }},
            {"$sort": {"total_books": -1}}
        ]
        return list(self.books.aggregate(pipeline))
    
    def get_member_history(self, member_id):
        """Get complete transaction history of a member"""
        pipeline = [
            {"$match": {"member_id": member_id}},
            {"$lookup": {
                "from": "books",
                "localField": "book_id",
                "foreignField": "_id",
                "as": "book"
            }},
            {"$unwind": "$book"},
            {"$sort": {"issue_date": -1}},
            {"$project": {
                "book_title": "$book.title",
                "isbn": 1,
                "issue_date": 1,
                "due_date": 1,
                "return_date": 1,
                "status": 1,
                "fine": 1
            }}
        ]
        return list(self.transactions.aggregate(pipeline))
    
    # ==================== UTILITY FUNCTIONS ====================
    
    def display_books(self, books):
        """Display books in formatted way"""
        if not books:
            print("No books found")
            return
        
        print("\n" + "="*100)
        print(f"{'ISBN':<15} {'Title':<30} {'Author':<25} {'Available':<10}")
        print("="*100)
        for book in books:
            print(f"{book['isbn']:<15} {book['title'][:28]:<30} {book['author'][:23]:<25} {book['available']}/{book['quantity']:<10}")
        print("="*100 + "\n")
    
    def display_members(self, members):
        """Display members in formatted way"""
        if not members:
            print("No members found")
            return
        
        print("\n" + "="*100)
        print(f"{'Member ID':<12} {'Name':<25} {'Email':<30} {'Books Issued':<15}")
        print("="*100)
        for member in members:
            print(f"{member['member_id']:<12} {member['name'][:23]:<25} {member['email'][:28]:<30} {member['books_issued']:<15}")
        print("="*100 + "\n")
    
    def close_connection(self):
        """Close MongoDB connection"""
        self.client.close()
        print("✓ Connection closed")


# ==================== DEMO USAGE ====================
def demo():
    """Demonstration of the Library Management System"""
    
    lms = LibraryManagementSystem()
    
    print("\n" + "="*60)
    print("LIBRARY MANAGEMENT SYSTEM - DEMO")
    print("="*60)
    
    # 1. Add Books (CREATE)
    print("\n1. ADDING BOOKS:")
    lms.add_book("978-0134685991", "Effective Java", "Joshua Bloch", "Programming", 5, "Addison-Wesley", 2018)
    lms.add_book("978-0596009205", "Head First Design Patterns", "Eric Freeman", "Programming", 3, "O'Reilly", 2004)
    lms.add_book("978-0132350884", "Clean Code", "Robert Martin", "Programming", 4, "Prentice Hall", 2008)
    lms.add_book("978-0201616224", "The Pragmatic Programmer", "Andy Hunt", "Programming", 2, "Addison-Wesley", 1999)
    
    # 2. Register Members (CREATE)
    print("\n2. REGISTERING MEMBERS:")
    lms.register_member("John Doe", "john@email.com", "1234567890", "123 Main St")
    lms.register_member("Jane Smith", "jane@email.com", "0987654321", "456 Oak Ave")
    lms.register_member("Bob Wilson", "bob@email.com", "5555555555", "789 Pine Rd")
    
    # 3. Display All Books (READ)
    print("\n3. ALL BOOKS IN LIBRARY:")
    books = lms.get_all_books()
    lms.display_books(books)
    
    # 4. Display All Members (READ)
    print("\n4. ALL REGISTERED MEMBERS:")
    members = lms.get_all_members()
    lms.display_members(members)
    
    # 5. Issue Books (TRANSACTION)
    print("\n5. ISSUING BOOKS:")
    lms.issue_book("MEM0001", "978-0134685991")
    lms.issue_book("MEM0001", "978-0596009205")
    lms.issue_book("MEM0002", "978-0132350884")
    
    # 6. Search Books (READ)
    print("\n6. SEARCHING BOOKS:")
    results = lms.search_books("Java", "title")
    print(f"Search results for 'Java':")
    lms.display_books(results)
    
    # 7. Update Book (UPDATE)
    print("\n7. UPDATING BOOK:")
    lms.update_book("978-0134685991", {"quantity": 6, "available": 4})
    
    # 8. Active Members with Issued Books (AGGREGATION)
    print("\n8. ACTIVE MEMBERS WITH BOOKS:")
    active = lms.get_active_members()
    for member in active:
        print(f"   {member['member_id']} - {member['name']}: {member['books_issued']} books")
    
    # 9. Return Book (TRANSACTION)
    print("\n9. RETURNING BOOK:")
    lms.return_book("MEM0001", "978-0134685991")
    
    # 10. Member History (AGGREGATION)
    print("\n10. MEMBER TRANSACTION HISTORY:")
    history = lms.get_member_history("MEM0001")
    for trans in history:
        print(f"   {trans['book_title'][:40]} - {trans['status']} (Fine: ${trans['fine']})")
    
    # 11. Category Statistics (AGGREGATION)
    print("\n11. CATEGORY STATISTICS:")
    stats = lms.get_category_statistics()
    for stat in stats:
        print(f"   {stat['_id']}: {stat['unique_titles']} titles, {stat['total_books']} total copies")
    
    # 12. Popular Books (AGGREGATION)
    print("\n12. MOST POPULAR BOOKS:")
    popular = lms.get_popular_books(5)
    for i, book in enumerate(popular, 1):
        print(f"   {i}. {book['title']} by {book['author']} - Issued {book['issue_count']} times")
    
    print("\n" + "="*60)
    print("DEMO COMPLETED SUCCESSFULLY!")
    print("="*60)
    
    lms.close_connection()


if __name__ == "__main__":
    demo()