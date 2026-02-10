"""
Admin configuration for financial app
"""
from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import Quote, QuoteItem, Invoice, InvoiceItem, Payment, Expense, Receipt

class QuoteResource(resources.ModelResource):
    """Resource for importing/exporting quotes"""
    
    class Meta:
        model = Quote
        fields = (
            'reference', 'client__name', 'quote_type', 'title', 'subtotal',
            'tax_rate', 'total_amount', 'status', 'quote_date', 'valid_until'
        )
        export_order = fields

class InvoiceResource(resources.ModelResource):
    """Resource for importing/exporting invoices"""
    
    class Meta:
        model = Invoice
        fields = (
            'reference', 'client__name', 'invoice_type', 'subtotal', 'tax_rate',
            'total_amount', 'amount_paid', 'status', 'date_issued', 'due_date'
        )
        export_order = fields

class PaymentResource(resources.ModelResource):
    """Resource for importing/exporting payments"""
    
    class Meta:
        model = Payment
        fields = (
            'reference', 'invoice__reference', 'amount', 'payment_date',
            'payment_method', 'is_validated', 'validated_date'
        )
        export_order = fields

class ExpenseResource(resources.ModelResource):
    """Resource for importing/exporting expenses"""
    
    class Meta:
        model = Expense
        fields = (
            'reference', 'description', 'category', 'amount', 'expense_date',
            'allocation_type', 'supplier', 'status', 'approved_date'
        )
        export_order = fields

class QuoteItemInline(admin.TabularInline):
    model = QuoteItem
    extra = 0
    fields = ['description', 'quantity', 'unit_price', 'total_price']
    readonly_fields = ['total_price']

class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 0
    fields = ['description', 'quantity', 'unit_price', 'total_price']
    readonly_fields = ['total_price']

class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    fields = ['reference', 'amount', 'payment_date', 'payment_method', 'is_validated']
    readonly_fields = ['reference']

@admin.register(Quote)
class QuoteAdmin(ImportExportModelAdmin):
    resource_class = QuoteResource
    list_display = [
        'reference', 'client', 'quote_type', 'title', 'total_amount',
        'status', 'quote_date', 'valid_until'
    ]
    list_filter = ['quote_type', 'status', 'quote_date']
    search_fields = ['reference', 'client__name', 'title']
    readonly_fields = ['reference', 'tax_amount', 'total_amount', 'created_at', 'updated_at']
    inlines = [QuoteItemInline]
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('reference', 'client', 'quote_type', 'title', 'description')
        }),
        ('Services liés', {
            'fields': ('formation_session', 'etude_project')
        }),
        ('Montants', {
            'fields': ('subtotal', 'tax_rate', 'tax_amount', 'total_amount')
        }),
        ('Validité et statut', {
            'fields': ('valid_until', 'status', 'sent_date', 'response_date')
        }),
        ('Conditions', {
            'fields': ('terms_conditions', 'notes')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(Invoice)
class InvoiceAdmin(ImportExportModelAdmin):
    resource_class = InvoiceResource
    list_display = [
        'reference', 'client', 'invoice_type', 'total_amount', 'amount_paid',
        'outstanding_amount', 'status', 'date_issued', 'due_date'
    ]
    list_filter = ['invoice_type', 'status', 'date_issued']
    search_fields = ['reference', 'client__name']
    readonly_fields = ['reference', 'tax_amount', 'total_amount', 'outstanding_amount', 'created_at', 'updated_at']
    inlines = [InvoiceItemInline, PaymentInline]
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('reference', 'client', 'invoice_type')
        }),
        ('Services liés', {
            'fields': ('formation_session', 'etude_project', 'quote')
        }),
        ('Montants', {
            'fields': ('subtotal', 'tax_rate', 'tax_amount', 'total_amount', 'amount_paid', 'outstanding_amount')
        }),
        ('Dates et statut', {
            'fields': ('date_issued', 'due_date', 'status')
        }),
        ('Conditions', {
            'fields': ('payment_terms', 'notes')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def outstanding_amount(self, obj):
        return obj.outstanding_amount
    outstanding_amount.short_description = 'Solde dû'

@admin.register(Payment)
class PaymentAdmin(ImportExportModelAdmin):
    resource_class = PaymentResource
    list_display = [
        'reference', 'invoice', 'amount', 'payment_date', 'payment_method',
        'is_validated', 'validated_by', 'validated_date'
    ]
    list_filter = ['payment_method', 'is_validated', 'payment_date']
    search_fields = ['reference', 'invoice__reference', 'bank_reference']
    readonly_fields = ['reference', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('reference', 'invoice', 'amount', 'payment_date')
        }),
        ('Mode de paiement', {
            'fields': ('payment_method', 'bank_reference')
        }),
        ('Validation', {
            'fields': ('is_validated', 'validated_by', 'validated_date')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(Expense)
class ExpenseAdmin(ImportExportModelAdmin):
    resource_class = ExpenseResource
    list_display = [
        'reference', 'description', 'category', 'amount', 'expense_date',
        'allocation_type', 'status', 'approved_by'
    ]
    list_filter = ['category', 'allocation_type', 'status', 'expense_date']
    search_fields = ['reference', 'description', 'supplier']
    readonly_fields = ['reference', 'net_amount', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('reference', 'description', 'category', 'supplier')
        }),
        ('Montants', {
            'fields': ('amount', 'tax_amount', 'net_amount', 'expense_date')
        }),
        ('Allocation', {
            'fields': ('allocation_type', 'formation_session', 'etude_project')
        }),
        ('Documentation', {
            'fields': ('receipt',)
        }),
        ('Approbation', {
            'fields': ('status', 'approved_by', 'approved_date')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def net_amount(self, obj):
        return obj.net_amount
    net_amount.short_description = 'Montant net'

@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):
    list_display = ['reference', 'payment', 'amount', 'receipt_date']
    list_filter = ['receipt_date']
    search_fields = ['reference', 'payment__reference']
    readonly_fields = ['reference', 'amount', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('reference', 'payment', 'amount', 'receipt_date')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(QuoteItem)
class QuoteItemAdmin(admin.ModelAdmin):
    list_display = ['quote', 'description', 'quantity', 'unit_price', 'total_price']
    list_filter = ['quote__quote_type']
    search_fields = ['description', 'quote__reference']

@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):
    list_display = ['invoice', 'description', 'quantity', 'unit_price', 'total_price']
    list_filter = ['invoice__invoice_type']
    search_fields = ['description', 'invoice__reference']