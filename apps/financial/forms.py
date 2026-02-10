"""
Forms for financial management
"""
from django import forms
from django.core.exceptions import ValidationError
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Fieldset, Submit, Row, Column, Div
from .models import Quote, QuoteItem, Invoice, InvoiceItem, Payment, Expense, Receipt
from decimal import Decimal

class QuoteForm(forms.ModelForm):
    """Form for creating and editing quotes"""
    
    class Meta:
        model = Quote
        fields = [
            'client', 'quote_type', 'formation_session', 'etude_project',
            'title', 'description', 'subtotal', 'tax_rate', 'valid_until',
            'terms_conditions', 'notes'
        ]
        widgets = {
            'valid_until': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'terms_conditions': forms.Textarea(attrs={'rows': 4}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Filter active clients
        from apps.clients.models import Client
        self.fields['client'].queryset = Client.objects.filter(is_active=True)
        
        # Make session/project fields optional initially
        self.fields['formation_session'].required = False
        self.fields['etude_project'].required = False
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations générales',
                Row(
                    Column('client', css_class='col-md-6'),
                    Column('quote_type', css_class='col-md-6')
                ),
                Row(
                    Column('formation_session', css_class='col-md-6'),
                    Column('etude_project', css_class='col-md-6')
                ),
                'title'
            ),
            Fieldset(
                'Description et conditions',
                'description',
                Row(
                    Column('subtotal', css_class='col-md-4'),
                    Column('tax_rate', css_class='col-md-4'),
                    Column('valid_until', css_class='col-md-4')
                ),
                'terms_conditions'
            ),
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean(self):
        cleaned_data = super().clean()
        quote_type = cleaned_data.get('quote_type')
        formation_session = cleaned_data.get('formation_session')
        etude_project = cleaned_data.get('etude_project')
        
        if quote_type == 'formation' and not formation_session:
            raise ValidationError("Une session de formation doit être sélectionnée pour ce type de devis.")
        
        if quote_type == 'etude' and not etude_project:
            raise ValidationError("Un projet d'étude doit être sélectionné pour ce type de devis.")
        
        return cleaned_data

class QuoteItemForm(forms.ModelForm):
    """Form for quote items"""
    
    class Meta:
        model = QuoteItem
        fields = ['description', 'quantity', 'unit_price']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'description',
            Row(
                Column('quantity', css_class='col-md-6'),
                Column('unit_price', css_class='col-md-6')
            ),
            Submit('submit', 'Ajouter', css_class='btn btn-primary')
        )

class InvoiceForm(forms.ModelForm):
    """Form for creating and editing invoices"""
    
    class Meta:
        model = Invoice
        fields = [
            'client', 'invoice_type', 'formation_session', 'etude_project', 'quote',
            'subtotal', 'tax_rate', 'due_date', 'payment_terms', 'notes'
        ]
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Filter active clients
        from apps.clients.models import Client
        self.fields['client'].queryset = Client.objects.filter(is_active=True)
        
        # Filter quotes by client if editing
        if self.instance.pk and self.instance.client:
            self.fields['quote'].queryset = Quote.objects.filter(
                client=self.instance.client,
                status='accepte'
            )
        else:
            self.fields['quote'].queryset = Quote.objects.filter(status='accepte')
        
        # Make optional fields
        self.fields['formation_session'].required = False
        self.fields['etude_project'].required = False
        self.fields['quote'].required = False
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations générales',
                Row(
                    Column('client', css_class='col-md-6'),
                    Column('invoice_type', css_class='col-md-6')
                ),
                Row(
                    Column('formation_session', css_class='col-md-4'),
                    Column('etude_project', css_class='col-md-4'),
                    Column('quote', css_class='col-md-4')
                )
            ),
            Fieldset(
                'Montants et échéances',
                Row(
                    Column('subtotal', css_class='col-md-4'),
                    Column('tax_rate', css_class='col-md-4'),
                    Column('due_date', css_class='col-md-4')
                ),
                'payment_terms'
            ),
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean(self):
        cleaned_data = super().clean()
        invoice_type = cleaned_data.get('invoice_type')
        formation_session = cleaned_data.get('formation_session')
        etude_project = cleaned_data.get('etude_project')
        
        if invoice_type == 'formation' and not formation_session:
            raise ValidationError("Une session de formation doit être sélectionnée.")
        
        if invoice_type == 'etude' and not etude_project:
            raise ValidationError("Un projet d'étude doit être sélectionné.")
        
        return cleaned_data

class InvoiceItemForm(forms.ModelForm):
    """Form for invoice items"""
    
    class Meta:
        model = InvoiceItem
        fields = ['description', 'quantity', 'unit_price']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'description',
            Row(
                Column('quantity', css_class='col-md-6'),
                Column('unit_price', css_class='col-md-6')
            ),
            Submit('submit', 'Ajouter', css_class='btn btn-primary')
        )

class PaymentForm(forms.ModelForm):
    """Form for recording payments"""
    
    class Meta:
        model = Payment
        fields = ['amount', 'payment_date', 'payment_method', 'bank_reference', 'notes']
        widgets = {
            'payment_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, invoice=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.invoice = invoice
        
        if invoice:
            # Set default amount to outstanding amount
            self.fields['amount'].initial = invoice.outstanding_amount
            # Set default date to today
            from django.utils import timezone
            self.fields['payment_date'].initial = timezone.now().date()
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('amount', css_class='col-md-6'),
                Column('payment_date', css_class='col-md-6')
            ),
            Row(
                Column('payment_method', css_class='col-md-6'),
                Column('bank_reference', css_class='col-md-6')
            ),
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        
        if self.invoice and amount:
            if amount > self.invoice.outstanding_amount:
                raise ValidationError(
                    f"Le montant ne peut pas dépasser le solde dû ({self.invoice.outstanding_amount} DA)."
                )
            if amount <= 0:
                raise ValidationError("Le montant doit être positif.")
        
        return amount

class ExpenseForm(forms.ModelForm):
    """Form for recording expenses"""
    
    class Meta:
        model = Expense
        fields = [
            'description', 'category', 'amount', 'tax_amount', 'expense_date',
            'allocation_type', 'formation_session', 'etude_project',
            'supplier', 'receipt', 'notes'
        ]
        widgets = {
            'expense_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Make allocation fields optional initially
        self.fields['formation_session'].required = False
        self.fields['etude_project'].required = False
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations générales',
                'description',
                Row(
                    Column('category', css_class='col-md-6'),
                    Column('supplier', css_class='col-md-6')
                ),
                Row(
                    Column('amount', css_class='col-md-4'),
                    Column('tax_amount', css_class='col-md-4'),
                    Column('expense_date', css_class='col-md-4')
                )
            ),
            Fieldset(
                'Allocation',
                'allocation_type',
                Row(
                    Column('formation_session', css_class='col-md-6'),
                    Column('etude_project', css_class='col-md-6')
                )
            ),
            'receipt',
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean(self):
        cleaned_data = super().clean()
        allocation_type = cleaned_data.get('allocation_type')
        formation_session = cleaned_data.get('formation_session')
        etude_project = cleaned_data.get('etude_project')
        
        if allocation_type == 'formation' and not formation_session:
            raise ValidationError("Une session de formation doit être sélectionnée.")
        
        if allocation_type == 'etude' and not etude_project:
            raise ValidationError("Un projet d'étude doit être sélectionné.")
        
        return cleaned_data

class ExpenseSearchForm(forms.Form):
    """Form for searching expenses"""
    search = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Description, fournisseur...'})
    )
    category = forms.ChoiceField(
        choices=[('', 'Toutes')] + Expense._meta.get_field('category').choices,
        required=False
    )
    status = forms.ChoiceField(
        choices=[('', 'Tous')] + Expense._meta.get_field('status').choices,
        required=False
    )
    allocation_type = forms.ChoiceField(
        choices=[('', 'Tous')] + Expense._meta.get_field('allocation_type').choices,
        required=False
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.form_method = 'GET'
        self.helper.layout = Layout(
            Row(
                Column('search', css_class='col-md-3'),
                Column('category', css_class='col-md-2'),
                Column('status', css_class='col-md-2'),
                Column('allocation_type', css_class='col-md-2'),
                Column('date_from', css_class='col-md-1.5'),
                Column('date_to', css_class='col-md-1.5')
            ),
            Submit('submit', 'Rechercher', css_class='btn btn-primary')
        )

class FinancialReportForm(forms.Form):
    """Form for generating financial reports"""
    report_type = forms.ChoiceField(
        choices=[
            ('revenue', 'Chiffre d\'affaires'),
            ('expenses', 'Dépenses'),
            ('margin', 'Analyse de marge'),
            ('cash_flow', 'Flux de trésorerie'),
            ('receivables', 'Créances clients')
        ],
        label="Type de rapport"
    )
    
    period_type = forms.ChoiceField(
        choices=[
            ('month', 'Mensuel'),
            ('quarter', 'Trimestriel'),
            ('year', 'Annuel'),
            ('custom', 'Période personnalisée')
        ],
        label="Période"
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="Du"
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="Au"
    )
    
    division = forms.ChoiceField(
        choices=[
            ('all', 'Toutes'),
            ('formation', 'Formations'),
            ('etude', 'Études')
        ],
        label="Division"
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('report_type', css_class='col-md-6'),
                Column('division', css_class='col-md-6')
            ),
            Row(
                Column('period_type', css_class='col-md-4'),
                Column('date_from', css_class='col-md-4'),
                Column('date_to', css_class='col-md-4')
            ),
            Submit('submit', 'Générer le rapport', css_class='btn btn-primary')
        )
    
    def clean(self):
        cleaned_data = super().clean()
        period_type = cleaned_data.get('period_type')
        date_from = cleaned_data.get('date_from')
        date_to = cleaned_data.get('date_to')
        
        if period_type == 'custom':
            if not date_from or not date_to:
                raise ValidationError("Les dates de début et fin sont requises pour une période personnalisée.")
            if date_from > date_to:
                raise ValidationError("La date de début doit être antérieure à la date de fin.")
        
        return cleaned_data