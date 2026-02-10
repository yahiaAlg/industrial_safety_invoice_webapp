"""
Core utility functions used across the application
"""
import re
from datetime import datetime, timedelta
from decimal import Decimal
from django.utils import timezone
from django.conf import settings

def generate_next_number(model_class, field_name, prefix='', length=6):
    """
    Generate next sequential number for invoices, quotes, etc.
    """
    last_obj = model_class.objects.filter(**{f'{field_name}__startswith': prefix}).order_by(f'-{field_name}').first()
    
    if last_obj:
        last_number = getattr(last_obj, field_name)
        # Extract numeric part
        numeric_part = re.findall(r'\d+', last_number)
        if numeric_part:
            next_num = int(numeric_part[-1]) + 1
        else:
            next_num = 1
    else:
        next_num = 1
    
    return f"{prefix}{next_num:0{length}d}"

def format_currency(amount, currency_code='DA'):
    """
    Format currency amount for display
    """
    if amount is None:
        return "0,00 DA"
    
    # Convert to Decimal for precise formatting
    if not isinstance(amount, Decimal):
        amount = Decimal(str(amount))
    
    # Format with thousand separators and 2 decimal places
    formatted = "{:,.2f}".format(amount).replace(',', ' ').replace('.', ',')
    return f"{formatted} {currency_code}"

def validate_algerian_phone(phone):
    """
    Validate Algerian phone number format
    """
    if not phone:
        return False
    
    # Remove spaces and dashes
    clean_phone = re.sub(r'[\s\-\(\)]', '', phone)
    
    # Check for +213 prefix or 0 prefix
    if clean_phone.startswith('+213'):
        clean_phone = '0' + clean_phone[4:]
    
    # Should be 10 digits starting with 0
    return re.match(r'^0[5-7]\d{8}$', clean_phone) is not None

def calculate_working_days(start_date, end_date):
    """
    Calculate working days between two dates (excluding weekends)
    """
    if not start_date or not end_date:
        return 0
    
    # Ensure dates are date objects
    if hasattr(start_date, 'date'):
        start_date = start_date.date()
    if hasattr(end_date, 'date'):
        end_date = end_date.date()
    
    # Calculate total days
    total_days = (end_date - start_date).days + 1
    
    # Calculate weekends
    weekends = 0
    current_date = start_date
    while current_date <= end_date:
        if current_date.weekday() >= 5:  # Saturday=5, Sunday=6
            weekends += 1
        current_date += timedelta(days=1)
    
    return max(0, total_days - weekends)

def get_quarter_dates(year, quarter):
    """
    Get start and end dates for a specific quarter
    """
    quarter_months = {
        1: (1, 3),
        2: (4, 6), 
        3: (7, 9),
        4: (10, 12)
    }
    
    start_month, end_month = quarter_months.get(quarter, (1, 3))
    start_date = datetime(year, start_month, 1).date()
    
    if end_month == 12:
        end_date = datetime(year, 12, 31).date()
    else:
        end_date = datetime(year, end_month + 1, 1).date() - timedelta(days=1)
    
    return start_date, end_date

def calculate_margin_percentage(revenue, expenses):
    """
    Calculate margin percentage
    """
    if not revenue or revenue == 0:
        return Decimal('0.00')
    
    if not expenses:
        expenses = Decimal('0.00')
    
    margin = revenue - expenses
    return (margin / revenue * 100).quantize(Decimal('0.01'))

class AlgerianDateUtils:
    """
    Utilities for handling Algerian business dates and holidays
    """
    
    @staticmethod
    def is_business_day(date):
        """Check if date is a business day (excludes Friday/Saturday)"""
        return date.weekday() < 4  # Monday=0 to Thursday=3
    
    @staticmethod
    def next_business_day(date):
        """Get next business day"""
        next_day = date + timedelta(days=1)
        while not AlgerianDateUtils.is_business_day(next_day):
            next_day += timedelta(days=1)
        return next_day
    
    @staticmethod
    def add_business_days(date, days):
        """Add business days to date"""
        current_date = date
        remaining_days = days
        
        while remaining_days > 0:
            current_date += timedelta(days=1)
            if AlgerianDateUtils.is_business_day(current_date):
                remaining_days -= 1
        
        return current_date