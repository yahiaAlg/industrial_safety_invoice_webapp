"""
URLs for financial management
"""
from django.urls import path
from . import views

app_name = 'financial'

urlpatterns = [
    # Dashboard
    path('', views.financial_dashboard_view, name='dashboard'),
    
    # Quotes
    path('quotes/', views.quote_list_view, name='quote_list'),
    path('quotes/create/', views.quote_create_view, name='quote_create'),
    path('quotes/<int:quote_id>/', views.quote_detail_view, name='quote_detail'),
    path('quotes/<int:quote_id>/edit/', views.quote_edit_view, name='quote_edit'),
    path('quotes/<int:quote_id>/delete/', views.quote_delete_view, name='quote_delete'),
    path('quotes/<int:quote_id>/send/', views.quote_send_view, name='quote_send'),
    path('quotes/<int:quote_id>/accept/', views.quote_accept_view, name='quote_accept'),
    path('quotes/<int:quote_id>/reject/', views.quote_reject_view, name='quote_reject'),
    path('quotes/<int:quote_id>/print/', views.quote_print_view, name='quote_print'),
    
    # Quote items
    path('quotes/<int:quote_id>/items/add/', views.quote_item_add_view, name='quote_item_add'),
    path('quote-items/<int:item_id>/edit/', views.quote_item_edit_view, name='quote_item_edit'),
    path('quote-items/<int:item_id>/delete/', views.quote_item_delete_view, name='quote_item_delete'),
    
    # Invoices
    path('invoices/', views.invoice_list_view, name='invoice_list'),
    path('invoices/create/', views.invoice_create_view, name='invoice_create'),
    path('invoices/<int:invoice_id>/', views.invoice_detail_view, name='invoice_detail'),
    path('invoices/<int:invoice_id>/edit/', views.invoice_edit_view, name='invoice_edit'),
    path('invoices/<int:invoice_id>/delete/', views.invoice_delete_view, name='invoice_delete'),
    path('invoices/<int:invoice_id>/print/', views.invoice_print_view, name='invoice_print'),
    path('invoices/<int:invoice_id>/send/', views.invoice_send_view, name='invoice_send'),
    
    # Invoice items
    path('invoices/<int:invoice_id>/items/add/', views.invoice_item_add_view, name='invoice_item_add'),
    path('invoice-items/<int:item_id>/edit/', views.invoice_item_edit_view, name='invoice_item_edit'),
    path('invoice-items/<int:item_id>/delete/', views.invoice_item_delete_view, name='invoice_item_delete'),
    
    # Payments
    path('payments/', views.payment_list_view, name='payment_list'),
    path('invoices/<int:invoice_id>/payments/add/', views.payment_add_view, name='payment_add'),
    path('payments/<int:payment_id>/', views.payment_detail_view, name='payment_detail'),
    path('payments/<int:payment_id>/edit/', views.payment_edit_view, name='payment_edit'),
    path('payments/<int:payment_id>/delete/', views.payment_delete_view, name='payment_delete'),
    path('payments/<int:payment_id>/validate/', views.payment_validate_view, name='payment_validate'),
    
    # Receipts
    path('receipts/', views.receipt_list_view, name='receipt_list'),
    path('receipts/<int:receipt_id>/', views.receipt_detail_view, name='receipt_detail'),
    path('receipts/<int:receipt_id>/print/', views.receipt_print_view, name='receipt_print'),
    
    # Expenses
    path('expenses/', views.expense_list_view, name='expense_list'),
    path('expenses/create/', views.expense_create_view, name='expense_create'),
    path('expenses/<int:expense_id>/', views.expense_detail_view, name='expense_detail'),
    path('expenses/<int:expense_id>/edit/', views.expense_edit_view, name='expense_edit'),
    path('expenses/<int:expense_id>/delete/', views.expense_delete_view, name='expense_delete'),
    path('expenses/<int:expense_id>/approve/', views.expense_approve_view, name='expense_approve'),
    path('expenses/<int:expense_id>/reject/', views.expense_reject_view, name='expense_reject'),
    
    # Reports
    path('reports/', views.financial_reports_view, name='reports'),
    path('reports/revenue/', views.revenue_report_view, name='revenue_report'),
    path('reports/expenses/', views.expense_report_view, name='expense_report'),
    path('reports/margin/', views.margin_report_view, name='margin_report'),
    path('reports/cash-flow/', views.cash_flow_report_view, name='cash_flow_report'),
    path('reports/receivables/', views.receivables_report_view, name='receivables_report'),
    
    # AJAX endpoints
    path('api/clients/<int:client_id>/quotes/', views.client_quotes_api, name='client_quotes_api'),
    path('api/invoices/overdue/', views.overdue_invoices_api, name='overdue_invoices_api'),
]