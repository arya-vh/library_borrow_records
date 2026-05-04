# Library Book Borrowing & Fine Calculation Engine

A Python application to process library borrow records, validate data, and calculate late return fines with comprehensive reporting.

## 📋 Overview

This application processes library book borrowing records and automatically:
- ✅ Validates book existence in the catalog
- ✅ Validates date formats and data integrity
- ✅ Calculates late return fines based on borrowing duration
- ✅ Generates detailed fine reports
- ✅ Produces book usage summaries

## 🎯 Features

- **Data Validation**: Rejects records with invalid books or malformed dates
- **Fine Calculation**: Automatically calculates fines for late returns
  - Borrow duration allowed: **5 days**
  - Fine per day: **Rs. 20** (customizable per book)
  - Formula: `(extra_days) × fine_per_day`
- **Comprehensive Reporting**: Generates two output CSV files with detailed analytics
- **Unit Testing**: Full test coverage with pytest

## 📦 Requirements

```
pandas>=1.3.0
pytest>=7.0.0
```

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/arya-vh/library_borrow_records.git
   cd library_borrow_records
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## 📊 Input Data Format

### books.csv
```
book_id,book_name,available_copies,fine_per_day
B001,Python Basics,10,5
B002,Data Science 101,5,10
B003,Machine Learning,7,15
B004,Deep Learning,3,20
B005,SQL Guide,8,7
```

### borrow_records.csv
```
record_id,user_id,book_id,borrow_date,return_date
R001,U001,B001,2024-10-01,2024-10-05
R002,U002,B002,2024-10-02,2024-10-15
R003,U003,B003,2024-10-03,2024-10-04
...
```

## 🏃 Usage

### Run the Processor
```bash
python library_processor.py
```

**Output:**
```
Processing library borrow records...
INVALID: Record R006 - Invalid date format
INVALID: Record R007 - Book B006 does not exist
Fine report generated: fine_report.csv
Book usage summary generated: book_usage_summary.csv
```

## 📋 Output Files

### fine_report.csv
Contains detailed information for each valid record:

| Field | Description |
|-------|-------------|
| `record_id` | Unique record identifier |
| `user_id` | User who borrowed the book |
| `book_id` | Book identifier |
| `borrow_date` | Date book was borrowed |
| `return_date` | Date book was returned |
| `days_borrowed` | Total days book was borrowed |
| `due_date` | Due date (5 days from borrow date) |
| `is_late` | Whether book was returned late |
| `fine_amount` | Fine in Rs. (0 if returned on time) |

**Example:**
```
record_id,user_id,book_id,borrow_date,return_date,days_borrowed,due_date,is_late,fine_amount
R001,U001,B001,2024-10-01,2024-10-05,4,,False,0
R002,U002,B002,2024-10-02,2024-10-15,13,,True,80
R004,U004,B004,2024-10-04,2024-10-20,16,,True,220
```

### book_usage_summary.csv
Summary statistics for each book:

| Field | Description |
|-------|-------------|
| `book_id` | Book identifier |
| `book_name` | Name of the book |
| `total_borrows` | Total number of times borrowed |
| `late_returns` | Number of late returns |
| `total_fine_collected` | Total fine amount collected |

**Example:**
```
book_id,book_name,total_borrows,late_returns,total_fine_collected
B001,Python Basics,1,0,0
B002,Data Science 101,2,2,200
B004,Deep Learning,2,2,520
```

## 🧪 Testing

Run all unit tests:
```bash
python -m pytest test_library_processor.py -v
```

### Test Coverage

The test suite validates all core functionality:

1. **test_invalid_book_rejected** ✅
   - Ensures records with non-existent book IDs are rejected

2. **test_invalid_date_ignored** ✅
   - Ensures records with invalid date formats are ignored

3. **test_no_fine_within_due_date** ✅
   - Verifies no fine is charged for returns within 5 days

4. **test_fine_calculation** ✅
   - Confirms accurate fine calculation
   - Example: 8 extra days × Rs.10/day = Rs.80

5. **test_late_return_flag** ✅
   - Validates the `is_late` flag is set correctly

**Test Results:**
```
test_library_processor.py::TestLibraryProcessor::test_invalid_book_rejected PASSED
test_library_processor.py::TestLibraryProcessor::test_invalid_date_ignored PASSED
test_library_processor.py::TestLibraryProcessor::test_no_fine_within_due_date PASSED
test_library_processor.py::TestLibraryProcessor::test_fine_calculation PASSED
test_library_processor.py::TestLibraryProcessor::test_late_return_flag PASSED

============================== 5 passed ==============================
```

## 🏗️ Project Structure

```
library_borrow_records/
├── library_processor.py          # Main application
├── test_library_processor.py     # Unit tests
├── books.csv                     # Book catalog
├── borrow_records.csv            # Borrow records data
├── fine_report.csv               # Generated: Fine details
├── book_usage_summary.csv        # Generated: Book statistics
├── requirements.txt              # Dependencies
└── README.md                      # This file
```

## 💡 Business Rules

- **Borrow Duration**: 5 days allowed per book
- **Fine Calculation**: `fine = (days_borrowed - 5) × fine_per_day`
- **Default Fine**: Rs. 20 per day (can be customized per book)
- **Data Validation**: 
  - Books must exist in catalog
  - Dates must be in `YYYY-MM-DD` format
  - Invalid records are skipped with error logging

## 📝 Example Calculation

**Scenario**: User borrows "Data Science 101" (B002, Rs.10/day) on 2024-10-02 and returns on 2024-10-15

```
Days Borrowed   = 13 days
Due Date        = 5 days (2024-10-07)
Extra Days      = 13 - 5 = 8 days
Fine            = 8 × Rs.10 = Rs.80
Late?           = Yes (marked as True)
```

## 🔧 Customization

### Change Fine Per Day
Edit `books.csv` and modify the `fine_per_day` column for each book.

### Change Borrow Duration
In `library_processor.py`, modify the class constant:
```python
class LibraryProcessor:
    BORROW_DURATION_DAYS = 5  # Change this value
```

## 📄 License

This project is open source and available under the MIT License.

## 👨‍💻 Author

Created for library management systems to automate fine calculation and reporting.

## 📞 Support

For issues or questions, please open an issue on the GitHub repository.

---

**Last Updated**: May 4, 2026  
**Status**: Production Ready ✅
