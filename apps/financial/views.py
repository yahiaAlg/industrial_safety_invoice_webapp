"""
Views for financial management
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Sum, Avg
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal

from .models import Quote, QuoteItem, Invoice, InvoiceItem, Payment, Expense, Receipt
from .forms import (
    QuoteForm, QuoteItemForm, InvoiceForm, InvoiceItemForm, PaymentForm,
    ExpenseForm, ExpenseSearchForm, FinancialReportForm
)

@login_required
def financial_dashboard_view(request):
    """Financial dashboard with key metrics"""
    # Date ranges
    today = timezone.now().date()
    first_day_month = today.replace(day=1)
    last_month = first_day_month - timedelta(days=1)
    first_day_last_month = last_month.replace(day=1)
    
    # Revenue metrics
    current_month_revenue = Invoice.objects.filter(
        date_issued__gte=first_day_month,
        date_issued__lte=today,
        status__in=['emise', 'partiellement_payee', 'payee']
    ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    
    last_month_revenue = Invoice.objects.filter(
        date_issued__gte=first_day_last_month,
        date_issued__lt=first_day_month,
        status__in=['emise', 'partiellement_payee', 'payee']
    ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    
    # Outstanding invoices
    outstanding_invoices = Invoice.objects.filter(
        status__in=['emise', 'partiellement_payee', 'impayee']
    )
    outstanding_amount = outstanding_invoices.aggregate(
        total=Sum('total_amount') - Sum('amount_paid')
    )['total'] or Decimal('0.00')
    
    # Overdue invoices
    overdue_invoices = outstanding_invoices.filter(due_date__lt=today)
    overdue_amount = overdue_invoices.aggregate(
        total=Sum('total_amount') - Sum('amount_paid')
    )['total'] or Decimal('0.00')
    
    # Recent payments
    recent_payments = Payment.objects.filter(
        is_validated=True
    ).order_by('-payment_date')[:5]
    
    # Pending expenses
    pending_expenses = Expense.objects.filter(status='en_attente').count()
    
    # Revenue by division
    formation_revenue = Invoice.objects.filter(
        invoice_type='formation',
        date_issued__gte=first_day_month,
        status__in=['emise', 'partiellement_payee', 'payee']
    ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    
    etude_revenue = current_month_revenue - formation_revenue
    
    context = {
        'current_month_revenue': current_month_revenue,
        'last_month_revenue': last_month_revenue,
        'revenue_trend': 'up' if current_month_revenue > last_month_revenue else 'down',
        'outstanding_amount': outstanding_amount,
        'outstanding_count': outstanding_invoices.count(),
        'overdue_amount': overdue_amount,
        'overdue_count': overdue_invoices.count(),
        'formation_revenue': formation_revenue,
        'etude_revenue': etude_revenue,
        'recent_payments': recent_payments,
        'pending_expenses': pending_expenses,
    }
    
    return render(request, 'financial/dashboard.html', context)

# Quote Views

@login_required
def quote_list_view(request):
    """List all quotes with filtering"""
    status_filter = request.GET.get('status', '')
    quote_type_filter = request.GET.get('type', '')
    client_filter = request.GET.get('client', '')
    
    quotes = Quote.objects.select_related('client').all()
    
    if status_filter:
        quotes = quotes.filter(status=status_filter)
    
    if quote_type_filter:
        quotes = quotes.filter(quote_type=quote_type_filter)
    
    if client_filter:
        quotes = quotes.filter(client_id=client_filter)
    
    quotes = quotes.order_by('-quote_date')
    
    paginator = Paginator(quotes, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    from apps.clients.models import Client
    clients = Client.objects.filter(is_active=True).order_by('name')
    
    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'quote_type_filter': quote_type_filter,
        'client_filter': client_filter,
        'clients': clients,
        'status_choices': Quote._meta.get_field('status').choices,
        'type_choices': Quote._meta.get_field('quote_type').choices,
    }
    return render(request, 'financial/quote_list.html', context)

@login_required
def quote_create_view(request):
    """Create new quote"""
    if request.method == 'POST':
        form = QuoteForm(request.POST)
        if form.is_valid():
            quote = form.save()
            messages.success(request, f'Devis {quote.reference} créé avec succès!')
            return redirect('financial:quote_detail', quote_id=quote.id)
    else:
        form = QuoteForm()
    
    return render(request, 'financial/quote_form.html', {
        'form': form,
        'title': 'Nouveau Devis'
    })

@login_required
def quote_detail_view(request, quote_id):
    """View quote details"""
    quote = get_object_or_404(Quote, id=quote_id)
    items = quote.items.all()
    
    context = {
        'quote': quote,
        'items': items,
    }
    return render(request, 'financial/quote_detail.html', context)

@login_required
def quote_edit_view(request, quote_id):
    """Edit quote"""
    quote = get_object_or_404(Quote, id=quote_id)
    
    if quote.status not in ['brouillon', 'envoye']:
        messages.error(request, 'Ce devis ne peut plus être modifié.')
        return redirect('financial:quote_detail', quote_id=quote.id)
    
    if request.method == 'POST':
        form = QuoteForm(request.POST, instance=quote)
        if form.is_valid():
            form.save()
            messages.success(request, 'Devis mis à jour avec succès!')
            return redirect('financial:quote_detail', quote_id=quote.id)
    else:
        form = QuoteForm(instance=quote)
    
    return render(request, 'financial/quote_form.html', {
        'form': form,
        'quote': quote,
        'title': f'Modifier {quote.reference}'
    })

@login_required
@require_http_methods(["POST"])
def quote_delete_view(request, quote_id):
    """Delete quote"""
    quote = get_object_or_404(Quote, id=quote_id)
    
    if quote.status != 'brouillon':
        return JsonResponse({
            'success': False,
            'error': 'Seuls les devis en brouillon peuvent être supprimés.'
        })
    
    quote_ref = quote.reference
    quote.delete()
    messages.success(request, f'Devis {quote_ref} supprimé avec succès!')
    return redirect('financial:quote_list')

@login_required
@require_http_methods(["POST"])
def quote_send_view(request, quote_id):
    """Send quote to client"""
    quote = get_object_or_404(Quote, id=quote_id)
    
    if quote.status != 'brouillon':
        return JsonResponse({
            'success': False,
            'error': 'Ce devis a déjà été envoyé.'
        })
    
    quote.status = 'envoye'
    quote.sent_date = timezone.now().date()
    quote.save()
    
    messages.success(request, f'Devis {quote.reference} envoyé au client.')
    return JsonResponse({'success': True})

@login_required
@require_http_methods(["POST"])
def quote_accept_view(request, quote_id):
    """Accept quote"""
    quote = get_object_or_404(Quote, id=quote_id)
    
    if not quote.can_be_accepted():
        return JsonResponse({
            'success': False,
            'error': 'Ce devis ne peut pas être accepté.'
        })
    
    quote.status = 'accepte'
    quote.response_date = timezone.now().date()
    quote.save()
    
    messages.success(request, f'Devis {quote.reference} accepté.')
    return JsonResponse({'success': True})

@login_required
@require_http_methods(["POST"])
def quote_reject_view(request, quote_id):
    """Reject quote"""
    quote = get_object_or_404(Quote, id=quote_id)
    
    quote.status = 'refuse'
    quote.response_date = timezone.now().date()
    quote.save()
    
    messages.success(request, f'Devis {quote.reference} refusé.')
    return JsonResponse({'success': True})

@login_required
def quote_print_view(request, quote_id):
    """Print quote"""
    quote = get_object_or_404(Quote, id=quote_id)
    items = quote.items.all()
    
    context = {
        'quote': quote,
        'items': items,
    }
    return render(request, 'financial/quote_print.html', context)

# Quote Item Views

@login_required
def quote_item_add_view(request, quote_id):
    """Add item to quote"""
    quote = get_object_or_404(Quote, id=quote_id)
    
    if quote.status not in ['brouillon']:
        messages.error(request, 'Impossible d\'ajouter des lignes à ce devis.')
        return redirect('financial:quote_detail', quote_id=quote.id)
    
    if request.method == 'POST':
        form = QuoteItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.quote = quote
            item.save()
            
            # Recalculate quote total
            quote.subtotal = quote.items.aggregate(
                total=Sum('total_price')
            )['total'] or Decimal('0.00')
            quote.save()
            
            messages.success(request, 'Ligne ajoutée avec succès!')
            return redirect('financial:quote_detail', quote_id=quote.id)
    else:
        form = QuoteItemForm()
    
    return render(request, 'financial/quote_item_form.html', {
        'form': form,
        'quote': quote,
        'title': 'Ajouter une ligne'
    })

@login_required
def quote_item_edit_view(request, item_id):
    """Edit quote item"""
    item = get_object_or_404(QuoteItem, id=item_id)
    
    if item.quote.status not in ['brouillon']:
        messages.error(request, 'Impossible de modifier cette ligne.')
        return redirect('financial:quote_detail', quote_id=item.quote.id)
    
    if request.method == 'POST':
        form = QuoteItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            
            # Recalculate quote total
            item.quote.subtotal = item.quote.items.aggregate(
                total=Sum('total_price')
            )['total'] or Decimal('0.00')
            item.quote.save()
            
            messages.success(request, 'Ligne mise à jour avec succès!')
            return redirect('financial:quote_detail', quote_id=item.quote.id)
    else:
        form = QuoteItemForm(instance=item)
    
    return render(request, 'financial/quote_item_form.html', {
        'form': form,
        'item': item,
        'quote': item.quote,
        'title': 'Modifier la ligne'
    })

@login_required
@require_http_methods(["POST"])
def quote_item_delete_view(request, item_id):
    """Delete quote item"""
    item = get_object_or_404(QuoteItem, id=item_id)
    quote_id = item.quote.id
    
    if item.quote.status not in ['brouillon']:
        return JsonResponse({
            'success': False,
            'error': 'Impossible de supprimer cette ligne.'
        })
    
    item.delete()
    
    # Recalculate quote total
    quote = item.quote
    quote.subtotal = quote.items.aggregate(
        total=Sum('total_price')
    )['total'] or Decimal('0.00')
    quote.save()
    
    messages.success(request, 'Ligne supprimée avec succès!')
    return redirect('financial:quote_detail', quote_id=quote_id)

# Invoice Views

@login_required
def invoice_list_view(request):
    """List all invoices with filtering"""
    status_filter = request.GET.get('status', '')
    invoice_type_filter = request.GET.get('type', '')
    client_filter = request.GET.get('client', '')
    overdue = request.GET.get('overdue', '')
    
    invoices = Invoice.objects.select_related('client').all()
    
    if status_filter:
        invoices = invoices.filter(status=status_filter)
    
    if invoice_type_filter:
        invoices = invoices.filter(invoice_type=invoice_type_filter)
    
    if client_filter:
        invoices = invoices.filter(client_id=client_filter)
    
    if overdue == 'true':
        invoices = invoices.filter(
            due_date__lt=timezone.now().date(),
            status__in=['emise', 'partiellement_payee', 'impayee']
        )
    
    invoices = invoices.order_by('-date_issued')
    
    paginator = Paginator(invoices, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    from apps.clients.models import Client
    clients = Client.objects.filter(is_active=True).order_by('name')
    
    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'invoice_type_filter': invoice_type_filter,
        'client_filter': client_filter,
        'overdue': overdue,
        'clients': clients,
        'status_choices': Invoice._meta.get_field('status').choices,
        'type_choices': Invoice._meta.get_field('invoice_type').choices,
    }
    return render(request, 'financial/invoice_list.html', context)

@login_required
def invoice_create_view(request):
    """Create new invoice"""
    if request.method == 'POST':
        form = InvoiceForm(request.POST)
        if form.is_valid():
            invoice = form.save(commit=False)
            # Set due date based on client payment terms
            if not invoice.due_date:
                payment_days = invoice.client.payment_terms_days or 30
                invoice.due_date = timezone.now().date() + timedelta(days=payment_days)
            invoice.save()
            
            messages.success(request, f'Facture {invoice.reference} créée avec succès!')
            return redirect('financial:invoice_detail', invoice_id=invoice.id)
    else:
        form = InvoiceForm()
    
    return render(request, 'financial/invoice_form.html', {
        'form': form,
        'title': 'Nouvelle Facture'
    })

@login_required
def invoice_detail_view(request, invoice_id):
    """View invoice details"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    items = invoice.items.all()
    payments = invoice.payments.filter(is_validated=True).order_by('-payment_date')
    
    context = {
        'invoice': invoice,
        'items': items,
        'payments': payments,
    }
    return render(request, 'financial/invoice_detail.html', context)

@login_required
def invoice_edit_view(request, invoice_id):
    """Edit invoice"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    
    if invoice.status not in ['brouillon']:
        messages.error(request, 'Cette facture ne peut plus être modifiée.')
        return redirect('financial:invoice_detail', invoice_id=invoice.id)
    
    if request.method == 'POST':
        form = InvoiceForm(request.POST, instance=invoice)
        if form.is_valid():
            form.save()
            messages.success(request, 'Facture mise à jour avec succès!')
            return redirect('financial:invoice_detail', invoice_id=invoice.id)
    else:
        form = InvoiceForm(instance=invoice)
    
    return render(request, 'financial/invoice_form.html', {
        'form': form,
        'invoice': invoice,
        'title': f'Modifier {invoice.reference}'
    })

@login_required
@require_http_methods(["POST"])
def invoice_delete_view(request, invoice_id):
    """Delete invoice"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    
    if invoice.status != 'brouillon':
        return JsonResponse({
            'success': False,
            'error': 'Seules les factures en brouillon peuvent être supprimées.'
        })
    
    invoice_ref = invoice.reference
    invoice.delete()
    messages.success(request, f'Facture {invoice_ref} supprimée avec succès!')
    return redirect('financial:invoice_list')

@login_required
def invoice_print_view(request, invoice_id):
    """Print invoice"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    items = invoice.items.all()
    
    context = {
        'invoice': invoice,
        'items': items,
    }
    return render(request, 'financial/invoice_print.html', context)

@login_required
@require_http_methods(["POST"])
def invoice_send_view(request, invoice_id):
    """Send invoice to client"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    
    if invoice.status == 'brouillon':
        invoice.status = 'emise'
        invoice.save()
    
    messages.success(request, f'Facture {invoice.reference} envoyée au client.')
    return JsonResponse({'success': True})

# Invoice Item Views (similar to quote items)

@login_required
def invoice_item_add_view(request, invoice_id):
    """Add item to invoice"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    
    if invoice.status not in ['brouillon']:
        messages.error(request, 'Impossible d\'ajouter des lignes à cette facture.')
        return redirect('financial:invoice_detail', invoice_id=invoice.id)
    
    if request.method == 'POST':
        form = InvoiceItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.invoice = invoice
            item.save()
            
            # Recalculate invoice total
            invoice.subtotal = invoice.items.aggregate(
                total=Sum('total_price')
            )['total'] or Decimal('0.00')
            invoice.save()
            
            messages.success(request, 'Ligne ajoutée avec succès!')
            return redirect('financial:invoice_detail', invoice_id=invoice.id)
    else:
        form = InvoiceItemForm()
    
    return render(request, 'financial/invoice_item_form.html', {
        'form': form,
        'invoice': invoice,
        'title': 'Ajouter une ligne'
    })

@login_required
def invoice_item_edit_view(request, item_id):
    """Edit invoice item"""
    item = get_object_or_404(InvoiceItem, id=item_id)
    
    if item.invoice.status not in ['brouillon']:
        messages.error(request, 'Impossible de modifier cette ligne.')
        return redirect('financial:invoice_detail', invoice_id=item.invoice.id)
    
    if request.method == 'POST':
        form = InvoiceItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            
            # Recalculate invoice total
            item.invoice.subtotal = item.invoice.items.aggregate(
                total=Sum('total_price')
            )['total'] or Decimal('0.00')
            item.invoice.save()
            
            messages.success(request, 'Ligne mise à jour avec succès!')
            return redirect('financial:invoice_detail', invoice_id=item.invoice.id)
    else:
        form = InvoiceItemForm(instance=item)
    
    return render(request, 'financial/invoice_item_form.html', {
        'form': form,
        'item': item,
        'invoice': item.invoice,
        'title': 'Modifier la ligne'
    })

@login_required
@require_http_methods(["POST"])
def invoice_item_delete_view(request, item_id):
    """Delete invoice item"""
    item = get_object_or_404(InvoiceItem, id=item_id)
    invoice_id = item.invoice.id
    
    if item.invoice.status not in ['brouillon']:
        return JsonResponse({
            'success': False,
            'error': 'Impossible de supprimer cette ligne.'
        })
    
    item.delete()
    
    # Recalculate invoice total
    invoice = item.invoice
    invoice.subtotal = invoice.items.aggregate(
        total=Sum('total_price')
    )['total'] or Decimal('0.00')
    invoice.save()
    
    messages.success(request, 'Ligne supprimée avec succès!')
    return redirect('financial:invoice_detail', invoice_id=invoice_id)

# Payment Views

@login_required
def payment_list_view(request):
    """List all payments"""
    payments = Payment.objects.select_related('invoice', 'invoice__client').order_by('-payment_date')
    
    paginator = Paginator(payments, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'financial/payment_list.html', context)

@login_required
def payment_add_view(request, invoice_id):
    """Add payment to invoice"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    
    if request.method == 'POST':
        form = PaymentForm(invoice, request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.invoice = invoice
            payment.save()
            messages.success(request, f'Paiement {payment.reference} enregistré avec succès!')
            return redirect('financial:invoice_detail', invoice_id=invoice.id)
    else:
        form = PaymentForm(invoice)
    
    return render(request, 'financial/payment_form.html', {
        'form': form,
        'invoice': invoice,
        'title': 'Nouveau Paiement'
    })

@login_required
def payment_detail_view(request, payment_id):
    """View payment details"""
    payment = get_object_or_404(Payment, id=payment_id)
    
    context = {
        'payment': payment,
    }
    return render(request, 'financial/payment_detail.html', context)

@login_required
def payment_edit_view(request, payment_id):
    """Edit payment"""
    payment = get_object_or_404(Payment, id=payment_id)
    
    if payment.is_validated:
        messages.error(request, 'Ce paiement ne peut plus être modifié.')
        return redirect('financial:payment_detail', payment_id=payment.id)
    
    if request.method == 'POST':
        form = PaymentForm(payment.invoice, request.POST, instance=payment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Paiement mis à jour avec succès!')
            return redirect('financial:payment_detail', payment_id=payment.id)
    else:
        form = PaymentForm(payment.invoice, instance=payment)
    
    return render(request, 'financial/payment_form.html', {
        'form': form,
        'payment': payment,
        'invoice': payment.invoice,
        'title': f'Modifier {payment.reference}'
    })

@login_required
@require_http_methods(["POST"])
def payment_delete_view(request, payment_id):
    """Delete payment"""
    payment = get_object_or_404(Payment, id=payment_id)
    
    if payment.is_validated:
        return JsonResponse({
            'success': False,
            'error': 'Ce paiement ne peut pas être supprimé.'
        })
    
    invoice_id = payment.invoice.id
    payment.delete()
    messages.success(request, 'Paiement supprimé avec succès!')
    return redirect('financial:invoice_detail', invoice_id=invoice_id)

@login_required
@require_http_methods(["POST"])
def payment_validate_view(request, payment_id):
    """Validate payment"""
    payment = get_object_or_404(Payment, id=payment_id)
    
    payment.is_validated = True
    payment.validated_by = request.user
    payment.validated_date = timezone.now().date()
    payment.save()
    
    messages.success(request, f'Paiement {payment.reference} validé.')
    return JsonResponse({'success': True})

# Receipt Views

@login_required
def receipt_list_view(request):
    """List all receipts"""
    receipts = Receipt.objects.select_related('payment', 'payment__invoice').order_by('-receipt_date')
    
    paginator = Paginator(receipts, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'financial/receipt_list.html', context)

@login_required
def receipt_detail_view(request, receipt_id):
    """View receipt details"""
    receipt = get_object_or_404(Receipt, id=receipt_id)
    
    context = {
        'receipt': receipt,
    }
    return render(request, 'financial/receipt_detail.html', context)

@login_required
def receipt_print_view(request, receipt_id):
    """Print receipt"""
    receipt = get_object_or_404(Receipt, id=receipt_id)
    
    context = {
        'receipt': receipt,
    }
    return render(request, 'financial/receipt_print.html', context)

# Expense Views

@login_required
def expense_list_view(request):
    """List all expenses with search and filtering"""
    form = ExpenseSearchForm(request.GET)
    expenses = Expense.objects.all()
    
    if form.is_valid():
        search = form.cleaned_data.get('search')
        category = form.cleaned_data.get('category')
        status = form.cleaned_data.get('status')
        allocation_type = form.cleaned_data.get('allocation_type')
        date_from = form.cleaned_data.get('date_from')
        date_to = form.cleaned_data.get('date_to')
        
        if search:
            expenses = expenses.filter(
                Q(description__icontains=search) |
                Q(supplier__icontains=search)
            )
        
        if category:
            expenses = expenses.filter(category=category)
        
        if status:
            expenses = expenses.filter(status=status)
        
        if allocation_type:
            expenses = expenses.filter(allocation_type=allocation_type)
        
        if date_from:
            expenses = expenses.filter(expense_date__gte=date_from)
        
        if date_to:
            expenses = expenses.filter(expense_date__lte=date_to)
    
    expenses = expenses.order_by('-expense_date')
    
    paginator = Paginator(expenses, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
    }
    return render(request, 'financial/expense_list.html', context)

@login_required
def expense_create_view(request):
    """Create new expense"""
    if request.method == 'POST':
        form = ExpenseForm(request.POST, request.FILES)
        if form.is_valid():
            expense = form.save()
            messages.success(request, f'Dépense {expense.reference} créée avec succès!')
            return redirect('financial:expense_detail', expense_id=expense.id)
    else:
        form = ExpenseForm()
    
    return render(request, 'financial/expense_form.html', {
        'form': form,
        'title': 'Nouvelle Dépense'
    })

@login_required
def expense_detail_view(request, expense_id):
    """View expense details"""
    expense = get_object_or_404(Expense, id=expense_id)
    
    context = {
        'expense': expense,
    }
    return render(request, 'financial/expense_detail.html', context)

@login_required
def expense_edit_view(request, expense_id):
    """Edit expense"""
    expense = get_object_or_404(Expense, id=expense_id)
    
    if expense.status == 'approuve':
        messages.error(request, 'Cette dépense ne peut plus être modifiée.')
        return redirect('financial:expense_detail', expense_id=expense.id)
    
    if request.method == 'POST':
        form = ExpenseForm(request.POST, request.FILES, instance=expense)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dépense mise à jour avec succès!')
            return redirect('financial:expense_detail', expense_id=expense.id)
    else:
        form = ExpenseForm(instance=expense)
    
    return render(request, 'financial/expense_form.html', {
        'form': form,
        'expense': expense,
        'title': f'Modifier {expense.reference}'
    })

@login_required
@require_http_methods(["POST"])
def expense_delete_view(request, expense_id):
    """Delete expense"""
    expense = get_object_or_404(Expense, id=expense_id)
    
    if expense.status == 'approuve':
        return JsonResponse({
            'success': False,
            'error': 'Cette dépense ne peut pas être supprimée.'
        })
    
    expense_ref = expense.reference
    expense.delete()
    messages.success(request, f'Dépense {expense_ref} supprimée avec succès!')
    return redirect('financial:expense_list')

@login_required
@require_http_methods(["POST"])
def expense_approve_view(request, expense_id):
    """Approve expense"""
    expense = get_object_or_404(Expense, id=expense_id)
    
    if expense.can_be_approved():
        expense.approve(request.user)
        messages.success(request, f'Dépense {expense.reference} approuvée.')
        return JsonResponse({'success': True})
    else:
        return JsonResponse({
            'success': False,
            'error': 'Cette dépense ne peut pas être approuvée.'
        })

@login_required
@require_http_methods(["POST"])
def expense_reject_view(request, expense_id):
    """Reject expense"""
    expense = get_object_or_404(Expense, id=expense_id)
    
    expense.status = 'rejete'
    expense.save()
    
    messages.success(request, f'Dépense {expense.reference} rejetée.')
    return JsonResponse({'success': True})

# Report Views

@login_required
def financial_reports_view(request):
    """Financial reports dashboard"""
    if request.method == 'POST':
        form = FinancialReportForm(request.POST)
        if form.is_valid():
            report_type = form.cleaned_data['report_type']
            
            if report_type == 'revenue':
                return redirect('financial:revenue_report')
            elif report_type == 'expenses':
                return redirect('financial:expense_report')
            elif report_type == 'margin':
                return redirect('financial:margin_report')
            elif report_type == 'cash_flow':
                return redirect('financial:cash_flow_report')
            elif report_type == 'receivables':
                return redirect('financial:receivables_report')
    else:
        form = FinancialReportForm()
    
    # Quick stats for dashboard
    today = timezone.now().date()
    current_month = today.replace(day=1)
    
    stats = {
        'total_revenue': Invoice.objects.filter(
            status__in=['emise', 'partiellement_payee', 'payee']
        ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00'),
        
        'monthly_revenue': Invoice.objects.filter(
            date_issued__gte=current_month,
            status__in=['emise', 'partiellement_payee', 'payee']
        ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00'),
        
        'outstanding_amount': Invoice.objects.filter(
            status__in=['emise', 'partiellement_payee', 'impayee']
        ).aggregate(
            total=Sum('total_amount') - Sum('amount_paid')
        )['total'] or Decimal('0.00'),
        
        'monthly_expenses': Expense.objects.filter(
            expense_date__gte=current_month,
            status='approuve'
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00'),
    }
    
    context = {
        'form': form,
        'stats': stats,
    }
    return render(request, 'financial/reports.html', context)

@login_required
def revenue_report_view(request):
    """Revenue analysis report"""
    # Implementation for revenue report
    context = {}
    return render(request, 'financial/revenue_report.html', context)

@login_required
def expense_report_view(request):
    """Expense analysis report"""
    # Implementation for expense report
    context = {}
    return render(request, 'financial/expense_report.html', context)

@login_required
def margin_report_view(request):
    """Margin analysis report"""
    # Implementation for margin report
    context = {}
    return render(request, 'financial/margin_report.html', context)

@login_required
def cash_flow_report_view(request):
    """Cash flow report"""
    # Implementation for cash flow report
    context = {}
    return render(request, 'financial/cash_flow_report.html', context)

@login_required
def receivables_report_view(request):
    """Accounts receivable report"""
    # Implementation for receivables report
    context = {}
    return render(request, 'financial/receivables_report.html', context)

# AJAX API Views

@login_required
def client_quotes_api(request, client_id):
    """Get quotes for a specific client"""
    quotes = Quote.objects.filter(
        client_id=client_id,
        status='accepte'
    ).values('id', 'reference', 'title', 'total_amount')
    
    return JsonResponse({'quotes': list(quotes)})

@login_required
def overdue_invoices_api(request):
    """Get overdue invoices for dashboard"""
    overdue_invoices = Invoice.objects.filter(
        due_date__lt=timezone.now().date(),
        status__in=['emise', 'partiellement_payee', 'impayee']
    ).select_related('client').values(
        'id', 'reference', 'client__name', 'total_amount', 'amount_paid', 'due_date'
    )[:10]
    
    return JsonResponse({'invoices': list(overdue_invoices)})