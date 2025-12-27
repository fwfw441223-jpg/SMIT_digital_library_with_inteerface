import streamlit as st
import pandas as pd
import os
import datetime

# import streamlit as st

class Book:
    def __init__(self, title, author, book_id, total_copies):
        self.title = title
        self.author = author
        self.book_id = book_id
        self.total_copies = total_copies
        self.available_copies = total_copies

class Library:
    def __init__(self):
        self.books = {} 
        self.borrowed_records = [] 
        self.pre_load_books()

    def pre_load_books(self):
        initial_data = [
            ["Python Programming", "Guido van Rossum", "P101", 5],
            ["Data Science Handbook", "Jake VanderPlas", "D202", 3],
            ["Deep Learning", "Ian Goodfellow", "DL303", 2],
            ["The Lean Startup", "Eric Ries", "LS404", 10],
            ["Clean Code", "Robert C. Martin", "CC505", 4]
        ]
        for b in initial_data:
            new_obj = Book(b[0], b[1], b[2], b[3])
            self.books[b[2]] = new_obj

    def add_new_book(self, title, author, book_id, copies):
        if book_id not in self.books:
            self.books[book_id] = Book(title, author, book_id, copies)
            return f"Success: '{title}' added to library!"
        return "Error: Book ID already exists."

    def search_by_title(self, title):
        return [b for b in self.books.values() if title.lower() in b.title.lower()]

    def search_by_author(self, author):
        return [b for b in self.books.values() if author.lower() in b.author.lower()]

    def borrow_book(self, book_id, student_name):
        if book_id in self.books:
            book = self.books[book_id]
            if book.available_copies > 0:
                book.available_copies -= 1
                self.borrowed_records.append({"Student": student_name, "Book": book.title, "ID": book_id})
                return f"Success: {student_name} borrowed '{book.title}'"
            return "Error: No copies available."
        return "Error: Book ID not found."

    def return_book(self, book_id):
        if book_id in self.books:
            book = self.books[book_id]
            if book.available_copies < book.total_copies:
                book.available_copies += 1
                return f"Success: '{book.title}' returned!"
            return "Error: All copies are already in the library."
        return "Error: Invalid Book ID."

st.set_page_config(page_title="SMIT Digital Library", page_icon="📚", layout="wide")

if 'library_system' not in st.session_state:
    st.session_state.library_system = Library()

lib = st.session_state.library_system

current_datetime = datetime.datetime.now() 
if 'start_time' not in st.session_state:
    st.session_state.start_time = current_datetime

time_diff = current_datetime - st.session_state.start_time
minutes_spent = int(time_diff.total_seconds() // 60)


st.sidebar.title("🔐 Access Portal")
role = st.sidebar.selectbox("Select Your Role", ["Student / User", "Librarian / Management"])

st.sidebar.markdown("---")
st.sidebar.write(f"📅 **Date:** {current_datetime.strftime('%d-%m-%Y')}")
st.sidebar.write(f"⏰ **Time:** {current_datetime.strftime('%I:%M %p')}")
st.sidebar.write(f"⏳ **Session Time:** {minutes_spent} minutes")

st.sidebar.markdown("---")
st.sidebar.info("📍 **Location:** SMIT Main Campus Bahadurabad, Karachi")
st.sidebar.info("📞 **Contact:** (021) 111729526")

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    
    image_path = "SMIT_logo.jpg.jpg" 
    if os.path.exists(image_path):
        st.image("SMIT_logo.jpg.jpg", width=800) 
    else:
        st.warning(f"⚠️ Image '{image_path}' nahi mili. Folder mein check karein.")
    
    
if role == "Student / User":
    st.markdown(f"""
        <div style="text-align: center;">
            <h1 style="color: #2E765E;"> Welcome to SMIT Digital Library!</h1>
            <p style="font-size: 18px;">Hum umeed karte hain ke aapka seekhne ka safar achha rahega. 
            Aap upar diye gaye menu se kitabein talash kar sakte hain.</p>
        </div>
    """, unsafe_allow_html=True)
else:
    st.markdown(f"""
        <div style="text-align: center;">
            <h1 style="color: #0E1117;">👨‍🏫 Welcome back, Admin!</h1>
            <p style="font-size: 18px;">Management portal mein khush-amdeed. 
            Aap yahan se inventory aur records ko control kar sakte hain.</p>
        </div>
    """, unsafe_allow_html=True)

st.markdown("---") 

if role == "Student / User":
    menu = ["View Catalog", "Search Books", "Borrow a Book"]
    choice = st.sidebar.radio("Student Menu", menu)

    if choice == "View Catalog":
        st.header("📋 Library Books")
        data = []
        for bid, b in lib.books.items():
            status = "Available" if b.available_copies > 0 else "Out of Stock"
            data.append([bid, b.title, b.author, f"{b.available_copies}/{b.total_copies}", status])
        df = pd.DataFrame(data, columns=["ID", "Title", "Author", "Stock", "Status"])
        st.table(df)

    elif choice == "Search Books":
        st.header("🔍 Search Catalog")
        s_query = st.text_input("Enter Book Title or Author")
        if s_query:
            results = lib.search_by_title(s_query) + lib.search_by_author(s_query)
            results = list({b.book_id: b for b in results}.values())
            if results:
                for b in results:
                    st.success(f"*{b.title}* | {b.author} (ID: {b.book_id}) - Copies: {b.available_copies}")
            else:
                st.error("No books found.")

    elif choice == "Borrow a Book":
        st.header("📖 Borrow Request")
        bid = st.text_input("Enter Book ID")
        s_name = st.text_input("Your Name")
        if st.button("Submit Request"):
            if bid and s_name:
                msg = lib.borrow_book(bid, s_name)
                st.toast(msg)
                st.write(msg)

else:
    password = st.sidebar.text_input("Enter Admin Password", type="password")
    if password == "smit123":
        menu = ["Dashboard", "Add New Book", "Return Management", "Borrowing Records"]
        choice = st.sidebar.radio("Admin Menu", menu)

        if choice == "Dashboard":
            st.header("📊 Library Overview")
            c1, c2 = st.columns(2)
            c1.metric("Total Titles", len(lib.books))
            c2.metric("Total Borrowed", len(lib.borrowed_records))
            data = [[b.book_id, b.title, b.available_copies] for b in lib.books.values()]
            st.dataframe(pd.DataFrame(data, columns=["ID", "Title", "Current Stock"]))

        elif choice == "Add New Book":
            st.header(" Add New Inventory")
            with st.form("add_form"):
                t = st.text_input("Title")
                a = st.text_input("Author")
                i = st.text_input("ID")
                c = st.number_input("Copies", min_value=1)
                if st.form_submit_button("Add Book"):
                    st.success(lib.add_new_book(t, a, i, c))

        elif choice == "Return Management":
            st.header("↩️ Process Returns")
            rid = st.text_input("Enter Book ID to Return")
            if st.button("Confirm Return"):
                st.write(lib.return_book(rid))

        elif choice == "Borrowing Records":
            st.header("📝 Borrowing History")
            if lib.borrowed_records:
                st.table(pd.DataFrame(lib.borrowed_records))
            else:
                st.write("No active borrowing records.")
    else:
        st.warning("Please enter the correct Admin Password.")