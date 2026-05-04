import pytest
import pandas as pd
from datetime import datetime, date
from pathlib import Path
import tempfile
import os
from library_processor import LibraryProcessor


@pytest.fixture
def temp_data_files():
    """Create temporary test data files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test books.csv
        books_data = {
            'book_id': ['B001', 'B002', 'B003'],
            'book_name': ['Python Basics', 'Data Science 101', 'Machine Learning'],
            'available_copies': [10, 5, 7],
            'fine_per_day': [5, 10, 15]
        }
        books_df = pd.DataFrame(books_data)
        books_path = os.path.join(tmpdir, 'books.csv')
        books_df.to_csv(books_path, index=False)
        
        # Create test borrow_records.csv
        records_data = {
            'record_id': ['R001', 'R002', 'R003', 'R004', 'R005', 'R006'],
            'user_id': ['U001', 'U002', 'U003', 'U004', 'U005', 'U006'],
            'book_id': ['B001', 'B002', 'B003', 'B999', 'B001', 'B002'],
            'borrow_date': ['2024-10-01', '2024-10-02', '2024-10-03', '2024-10-04', '2024-10-05', '2024-10-06'],
            'return_date': ['2024-10-05', '2024-10-15', '2024-10-04', '2024-10-08', '2024-10-07', 'invalid_date']
        }
        records_df = pd.DataFrame(records_data)
        records_path = os.path.join(tmpdir, 'borrow_records.csv')
        records_df.to_csv(records_path, index=False)
        
        yield books_path, records_path


class TestLibraryProcessor:
    """Test suite for LibraryProcessor."""
    
    def test_invalid_book_rejected(self, temp_data_files):
        """Test that invalid books (non-existent book_id) are rejected."""
        books_path, records_path = temp_data_files
        processor = LibraryProcessor(books_path, records_path)
        
        # Process records
        processor.process_records()
        
        # Check that record with invalid book (B999) is not in fine_report
        record_ids = [r['record_id'] for r in processor.fine_report]
        
        # R004 has book_id B999 which doesn't exist, so it should be rejected
        assert 'R004' not in record_ids, "Invalid book should be rejected"
        
        # Valid books should be processed
        assert 'R001' in record_ids, "Valid book B001 should be processed"
        assert 'R002' in record_ids, "Valid book B002 should be processed"
    
    def test_invalid_date_ignored(self, temp_data_files):
        """Test that records with invalid dates are ignored."""
        books_path, records_path = temp_data_files
        processor = LibraryProcessor(books_path, records_path)
        
        # Process records
        processor.process_records()
        
        # Check that record with invalid date is not in fine_report
        record_ids = [r['record_id'] for r in processor.fine_report]
        
        # R006 has invalid_date as return_date, so it should be ignored
        assert 'R006' not in record_ids, "Invalid date should be ignored"
    
    def test_no_fine_within_due_date(self, temp_data_files):
        """Test that no fine is charged if returned within 5 days."""
        books_path, records_path = temp_data_files
        processor = LibraryProcessor(books_path, records_path)
        
        # Process records
        processor.process_records()
        
        # R001: borrowed 2024-10-01, returned 2024-10-05 (4 days) - within 5 days
        r001 = next((r for r in processor.fine_report if r['record_id'] == 'R001'), None)
        assert r001 is not None, "R001 should be processed"
        assert r001['fine_amount'] == 0, "No fine should be charged for return within 5 days"
        assert r001['is_late'] == False, "Should not be marked as late"
        
        # R003: borrowed 2024-10-03, returned 2024-10-04 (1 day) - within 5 days
        r003 = next((r for r in processor.fine_report if r['record_id'] == 'R003'), None)
        assert r003 is not None, "R003 should be processed"
        assert r003['fine_amount'] == 0, "No fine should be charged for return within 5 days"
        assert r003['is_late'] == False, "Should not be marked as late"
    
    def test_fine_calculation(self, temp_data_files):
        """Test that fine is correctly calculated for late returns."""
        books_path, records_path = temp_data_files
        processor = LibraryProcessor(books_path, records_path)
        
        # Process records
        processor.process_records()
        
        # R002: borrowed 2024-10-02, returned 2024-10-15
        # Days borrowed: 13 days
        # Extra days: 13 - 5 = 8 days
        # Fine: 8 * 10 (fine_per_day for B002) = 80
        r002 = next((r for r in processor.fine_report if r['record_id'] == 'R002'), None)
        assert r002 is not None, "R002 should be processed"
        assert r002['fine_amount'] == 80, f"Fine should be 80, got {r002['fine_amount']}"
        assert r002['days_borrowed'] == 13, "Days borrowed should be 13"
    
    def test_late_return_flag(self, temp_data_files):
        """Test that late return flag is set correctly."""
        books_path, records_path = temp_data_files
        processor = LibraryProcessor(books_path, records_path)
        
        # Process records
        processor.process_records()
        
        # R002: 13 days borrowed (> 5 days) - should be marked as late
        r002 = next((r for r in processor.fine_report if r['record_id'] == 'R002'), None)
        assert r002 is not None, "R002 should be processed"
        assert r002['is_late'] == True, "R002 should be marked as late"
        
        # R001: 4 days borrowed (< 5 days) - should not be marked as late
        r001 = next((r for r in processor.fine_report if r['record_id'] == 'R001'), None)
        assert r001 is not None, "R001 should be processed"
        assert r001['is_late'] == False, "R001 should not be marked as late"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
