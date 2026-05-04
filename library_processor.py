import pandas as pd
from datetime import datetime
from pathlib import Path


class LibraryProcessor:
    """Process library borrow records and calculate fines."""
    
    BORROW_DURATION_DAYS = 5
    DEFAULT_FINE_PER_DAY = 20  # Rs.20
    
    def __init__(self, books_csv, borrow_records_csv):
        """Initialize processor with book and borrow record files."""
        self.books_df = pd.read_csv(books_csv)
        self.borrow_records_df = pd.read_csv(borrow_records_csv)
        self.fine_report = []
        self.book_usage = {}
    
    def validate_book_exists(self, book_id):
        """Check if book exists in books catalog."""
        return book_id in self.books_df['book_id'].values
    
    def validate_date(self, date_str):
        """Validate and parse date string."""
        try:
            return datetime.strptime(date_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            return None
    
    def get_fine_per_day(self, book_id):
        """Get fine per day for a specific book."""
        book = self.books_df[self.books_df['book_id'] == book_id]
        if book.empty:
            return self.DEFAULT_FINE_PER_DAY
        return book['fine_per_day'].values[0]
    
    def calculate_fine(self, borrow_date, return_date, fine_per_day):
        """Calculate fine based on borrow and return dates."""
        days_borrowed = (return_date - borrow_date).days
        extra_days = days_borrowed - self.BORROW_DURATION_DAYS
        
        if extra_days <= 0:
            return 0
        
        return extra_days * fine_per_day
    
    def process_records(self):
        """Process all borrow records and calculate fines."""
        for _, record in self.borrow_records_df.iterrows():
            record_id = record['record_id']
            user_id = record['user_id']
            book_id = record['book_id']
            borrow_date_str = record['borrow_date']
            return_date_str = record['return_date']
            
            # Validate book exists
            if not self.validate_book_exists(book_id):
                print(f"INVALID: Record {record_id} - Book {book_id} does not exist")
                continue
            
            # Validate dates
            borrow_date = self.validate_date(borrow_date_str)
            return_date = self.validate_date(return_date_str)
            
            if borrow_date is None or return_date is None:
                print(f"INVALID: Record {record_id} - Invalid date format")
                continue
            
            # Get fine per day for this book
            fine_per_day = self.get_fine_per_day(book_id)
            
            # Calculate fine
            fine = self.calculate_fine(borrow_date, return_date, fine_per_day)
            
            # Determine if late
            days_borrowed = (return_date - borrow_date).days
            is_late = days_borrowed > self.BORROW_DURATION_DAYS
            
            # Add to fine report
            self.fine_report.append({
                'record_id': record_id,
                'user_id': user_id,
                'book_id': book_id,
                'borrow_date': borrow_date_str,
                'return_date': return_date_str,
                'days_borrowed': days_borrowed,
                'due_date': None,  # Will calculate
                'is_late': is_late,
                'fine_amount': fine
            })
            
            # Update book usage
            if book_id not in self.book_usage:
                self.book_usage[book_id] = {
                    'total_borrows': 0,
                    'total_fine': 0,
                    'late_returns': 0
                }
            
            self.book_usage[book_id]['total_borrows'] += 1
            self.book_usage[book_id]['total_fine'] += fine
            if is_late:
                self.book_usage[book_id]['late_returns'] += 1
    
    def generate_fine_report(self, output_file='fine_report.csv'):
        """Generate fine report CSV."""
        if not self.fine_report:
            print("No valid records to process")
            return
        
        report_df = pd.DataFrame(self.fine_report)
        report_df.to_csv(output_file, index=False)
        print(f"Fine report generated: {output_file}")
        return report_df
    
    def generate_book_usage_summary(self, output_file='book_usage_summary.csv'):
        """Generate book usage summary CSV."""
        if not self.book_usage:
            print("No book usage data to process")
            return
        
        summary_data = []
        for book_id, usage in self.book_usage.items():
            book_name = self.books_df[self.books_df['book_id'] == book_id]['book_name'].values[0]
            summary_data.append({
                'book_id': book_id,
                'book_name': book_name,
                'total_borrows': usage['total_borrows'],
                'late_returns': usage['late_returns'],
                'total_fine_collected': usage['total_fine']
            })
        
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_csv(output_file, index=False)
        print(f"Book usage summary generated: {output_file}")
        return summary_df
    
    def run(self):
        """Run complete processing pipeline."""
        print("Processing library borrow records...")
        self.process_records()
        self.generate_fine_report()
        self.generate_book_usage_summary()


if __name__ == "__main__":
    processor = LibraryProcessor('books.csv', 'borrow_records.csv')
    processor.run()
