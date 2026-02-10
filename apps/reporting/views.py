"""
Views for reporting and analytics
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Sum, Avg, F
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import datetime, timedelta, date
from decimal import Decimal
import json

from .models import ReportTemplate, ReportExecution, Dashboard, KPIDefinition, KPIValue
from .forms import (
    ReportParametersForm, FinancialReportForm, OperationalReportForm,
    DashboardForm, KPIDefinitionForm, ReportScheduleForm
)

@login_required
def reporting_dashboard_view(request):
    """Main reporting dashboard"""
    # Quick stats
    today = timezone.now().date()
    current_month = today.replace(day=1)
    
    # Financial KPIs
    from apps.financial.models import Invoice, Payment, Expense
    
    monthly_revenue = Invoice.objects.filter(
        date_issued__gte=current_month,
        status__in=['emise', 'partiellement_payee', 'payee']
    ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    
    monthly_expenses = Expense.objects.filter(
        expense_date__gte=current_month,
        status='approuve'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    
    outstanding_amount = Invoice.objects.filter(
        status__in=['emise', 'partiellement_payee', 'impayee']
    ).aggregate(
        total=Sum(F('total_amount') - F('amount_paid'))
    )['total'] or Decimal('0.00')
    
    # Operational KPIs
    from apps.formations.models import Session
    from apps.etudes.models import StudyProject
    
    active_sessions = Session.objects.filter(
        status__in=['confirmee', 'en_cours']
    ).count()
    
    active_projects = StudyProject.objects.filter(
        status='en_cours'
    ).count()
    
    # Resource utilization
    from apps.resources.models import Trainer, Engineer
    
    total_trainers = Trainer.objects.filter(is_active=True).count()
    total_engineers = Engineer.objects.filter(is_active=True).count()
    
    # Recent report executions
    recent_executions = ReportExecution.objects.select_related('template').order_by('-start_time')[:5]
    
    context = {
        'monthly_revenue': monthly_revenue,
        'monthly_expenses': monthly_expenses,
        'monthly_margin': monthly_revenue - monthly_expenses,
        'outstanding_amount': outstanding_amount,
        'active_sessions': active_sessions,
        'active_projects': active_projects,
        'total_trainers': total_trainers,
        'total_engineers': total_engineers,
        'recent_executions': recent_executions,
    }
    
    return render(request, 'reporting/dashboard.html', context)

# Financial Reports

@login_required
def financial_reports_view(request):
    """Financial reports menu"""
    if request.method == 'POST':
        form = FinancialReportForm(request.POST)
        if form.is_valid():
            report_type = form.cleaned_data['report_type']
            # Redirect to specific report with parameters
            return redirect(f'reporting:{report_type}_report')
    else:
        form = FinancialReportForm()
    
    context = {
        'form': form,
    }
    return render(request, 'reporting/financial_reports.html', context)

@login_required
def revenue_report_view(request):
    """Revenue analysis report"""
    form = ReportParametersForm(request.GET)
    
    if form.is_valid():
        date_from = form.cleaned_data['date_from']
        date_to = form.cleaned_data['date_to']
        division = form.cleaned_data['division']
        client = form.cleaned_data['client']
    else:
        # Default to current month
        today = timezone.now().date()
        date_from = today.replace(day=1)
        date_to = today
        division = 'all'
        client = None
    
    # Base query
    from apps.financial.models import Invoice
    invoices = Invoice.objects.filter(
        date_issued__gte=date_from,
        date_issued__lte=date_to,
        status__in=['emise', 'partiellement_payee', 'payee']
    )
    
    if division != 'all':
        invoices = invoices.filter(invoice_type=division)
    
    if client:
        invoices = invoices.filter(client=client)
    
    # Revenue by division
    revenue_by_division = invoices.values('invoice_type').annotate(
        total=Sum('total_amount'),
        count=Count('id')
    ).order_by('invoice_type')
    
    # Revenue by month
    revenue_by_month = invoices.extra(
        select={'month': "strftime('%%Y-%%m', date_issued)"}
    ).values('month').annotate(
        total=Sum('total_amount'),
        count=Count('id')
    ).order_by('month')
    
    # Top clients
    top_clients = invoices.values('client__name').annotate(
        total=Sum('total_amount'),
        count=Count('id')
    ).order_by('-total')[:10]
    
    # Summary
    total_revenue = invoices.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    total_invoices = invoices.count()
    average_invoice = total_revenue / total_invoices if total_invoices > 0 else Decimal('0.00')
    
    context = {
        'form': form,
        'date_from': date_from,
        'date_to': date_to,
        'total_revenue': total_revenue,
        'total_invoices': total_invoices,
        'average_invoice': average_invoice,
        'revenue_by_division': revenue_by_division,
        'revenue_by_month': revenue_by_month,
        'top_clients': top_clients,
    }
    
    return render(request, 'reporting/revenue_report.html', context)

@login_required
def expense_report_view(request):
    """Expense analysis report"""
    form = ReportParametersForm(request.GET)
    
    if form.is_valid():
        date_from = form.cleaned_data['date_from']
        date_to = form.cleaned_data['date_to']
    else:
        today = timezone.now().date()
        date_from = today.replace(day=1)
        date_to = today
    
    # Base query
    from apps.financial.models import Expense
    expenses = Expense.objects.filter(
        expense_date__gte=date_from,
        expense_date__lte=date_to,
        status='approuve'
    )
    
    # Expenses by category
    expenses_by_category = expenses.values('category').annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('-total')
    
    # Expenses by allocation type
    expenses_by_allocation = expenses.values('allocation_type').annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('allocation_type')
    
    # Monthly trend
    expenses_by_month = expenses.extra(
        select={'month': "strftime('%%Y-%%m', expense_date)"}
    ).values('month').annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('month')
    
    # Summary
    total_expenses = expenses.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    total_count = expenses.count()
    average_expense = total_expenses / total_count if total_count > 0 else Decimal('0.00')
    
    context = {
        'form': form,
        'date_from': date_from,
        'date_to': date_to,
        'total_expenses': total_expenses,
        'total_count': total_count,
        'average_expense': average_expense,
        'expenses_by_category': expenses_by_category,
        'expenses_by_allocation': expenses_by_allocation,
        'expenses_by_month': expenses_by_month,
    }
    
    return render(request, 'reporting/expense_report.html', context)

@login_required
def margin_analysis_view(request):
    """Margin analysis report"""
    form = ReportParametersForm(request.GET)
    
    if form.is_valid():
        date_from = form.cleaned_data['date_from']
        date_to = form.cleaned_data['date_to']
        division = form.cleaned_data['division']
    else:
        today = timezone.now().date()
        date_from = today.replace(day=1)
        date_to = today
        division = 'all'
    
    # Revenue data
    from apps.financial.models import Invoice, Expense
    
    invoices = Invoice.objects.filter(
        date_issued__gte=date_from,
        date_issued__lte=date_to,
        status__in=['emise', 'partiellement_payee', 'payee']
    )
    
    if division != 'all':
        invoices = invoices.filter(invoice_type=division)
    
    total_revenue = invoices.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    
    # Direct expenses
    direct_expenses = Expense.objects.filter(
        expense_date__gte=date_from,
        expense_date__lte=date_to,
        status='approuve',
        allocation_type__in=['formation', 'etude']
    )
    
    if division == 'formation':
        direct_expenses = direct_expenses.filter(allocation_type='formation')
    elif division == 'etude':
        direct_expenses = direct_expenses.filter(allocation_type='etude')
    
    total_direct_expenses = direct_expenses.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    
    # Overhead expenses
    overhead_expenses = Expense.objects.filter(
        expense_date__gte=date_from,
        expense_date__lte=date_to,
        status='approuve',
        allocation_type='general'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    
    # Calculate margins
    gross_margin = total_revenue - total_direct_expenses
    net_margin = gross_margin - overhead_expenses
    
    gross_margin_percent = (gross_margin / total_revenue * 100) if total_revenue > 0 else Decimal('0.00')
    net_margin_percent = (net_margin / total_revenue * 100) if total_revenue > 0 else Decimal('0.00')
    
    # Margin by division
    margin_by_division = []
    for div_type in ['formation', 'etude']:
        div_revenue = invoices.filter(invoice_type=div_type).aggregate(
            total=Sum('total_amount')
        )['total'] or Decimal('0.00')
        
        div_expenses = direct_expenses.filter(allocation_type=div_type).aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0.00')
        
        div_margin = div_revenue - div_expenses
        div_margin_percent = (div_margin / div_revenue * 100) if div_revenue > 0 else Decimal('0.00')
        
        margin_by_division.append({
            'division': div_type,
            'revenue': div_revenue,
            'expenses': div_expenses,
            'margin': div_margin,
            'margin_percent': div_margin_percent
        })
    
    context = {
        'form': form,
        'date_from': date_from,
        'date_to': date_to,
        'total_revenue': total_revenue,
        'total_direct_expenses': total_direct_expenses,
        'overhead_expenses': overhead_expenses,
        'gross_margin': gross_margin,
        'net_margin': net_margin,
        'gross_margin_percent': gross_margin_percent,
        'net_margin_percent': net_margin_percent,
        'margin_by_division': margin_by_division,
    }
    
    return render(request, 'reporting/margin_analysis.html', context)

@login_required
def cash_flow_report_view(request):
    """Cash flow report"""
    form = ReportParametersForm(request.GET)
    
    if form.is_valid():
        date_from = form.cleaned_data['date_from']
        date_to = form.cleaned_data['date_to']
    else:
        today = timezone.now().date()
        date_from = today.replace(day=1)
        date_to = today
    
    # Cash inflows (payments received)
    from apps.financial.models import Payment, Expense
    
    inflows = Payment.objects.filter(
        payment_date__gte=date_from,
        payment_date__lte=date_to,
        is_validated=True
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    
    # Cash outflows (expenses paid)
    outflows = Expense.objects.filter(
        expense_date__gte=date_from,
        expense_date__lte=date_to,
        status='approuve'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    
    # Net cash flow
    net_cash_flow = inflows - outflows
    
    # Monthly cash flow
    monthly_inflows = Payment.objects.filter(
        payment_date__gte=date_from,
        payment_date__lte=date_to,
        is_validated=True
    ).extra(
        select={'month': "strftime('%%Y-%%m', payment_date)"}
    ).values('month').annotate(
        total=Sum('amount')
    ).order_by('month')
    
    monthly_outflows = Expense.objects.filter(
        expense_date__gte=date_from,
        expense_date__lte=date_to,
        status='approuve'
    ).extra(
        select={'month': "strftime('%%Y-%%m', expense_date)"}
    ).values('month').annotate(
        total=Sum('amount')
    ).order_by('month')
    
    context = {
        'form': form,
        'date_from': date_from,
        'date_to': date_to,
        'inflows': inflows,
        'outflows': outflows,
        'net_cash_flow': net_cash_flow,
        'monthly_inflows': monthly_inflows,
        'monthly_outflows': monthly_outflows,
    }
    
    return render(request, 'reporting/cash_flow_report.html', context)

@login_required
def receivables_report_view(request):
    """Accounts receivable report"""
    from apps.financial.models import Invoice
    
    # Outstanding invoices
    outstanding_invoices = Invoice.objects.filter(
        status__in=['emise', 'partiellement_payee', 'impayee']
    ).select_related('client').annotate(
        outstanding=F('total_amount') - F('amount_paid')
    ).order_by('due_date')
    
    # Aging analysis
    today = timezone.now().date()
    
    aging_buckets = {
        'current': outstanding_invoices.filter(due_date__gte=today),
        '1_30': outstanding_invoices.filter(
            due_date__lt=today,
            due_date__gte=today - timedelta(days=30)
        ),
        '31_60': outstanding_invoices.filter(
            due_date__lt=today - timedelta(days=30),
            due_date__gte=today - timedelta(days=60)
        ),
        '61_90': outstanding_invoices.filter(
            due_date__lt=today - timedelta(days=60),
            due_date__gte=today - timedelta(days=90)
        ),
        'over_90': outstanding_invoices.filter(
            due_date__lt=today - timedelta(days=90)
        ),
    }
    
    aging_summary = {}
    for bucket, invoices in aging_buckets.items():
        aging_summary[bucket] = {
            'count': invoices.count(),
            'amount': invoices.aggregate(
                total=Sum(F('total_amount') - F('amount_paid'))
            )['total'] or Decimal('0.00')
        }
    
    # Top debtors
    top_debtors = outstanding_invoices.values('client__name').annotate(
        total_outstanding=Sum(F('total_amount') - F('amount_paid')),
        invoice_count=Count('id')
    ).order_by('-total_outstanding')[:10]
    
    context = {
        'outstanding_invoices': outstanding_invoices[:20],  # Limit for display
        'aging_summary': aging_summary,
        'top_debtors': top_debtors,
        'total_outstanding': sum(bucket['amount'] for bucket in aging_summary.values()),
    }
    
    return render(request, 'reporting/receivables_report.html', context)

@login_required
def profitability_report_view(request):
    """Profitability analysis by service"""
    form = ReportParametersForm(request.GET)
    
    if form.is_valid():
        date_from = form.cleaned_data['date_from']
        date_to = form.cleaned_data['date_to']
    else:
        today = timezone.now().date()
        date_from = today.replace(day=1)
        date_to = today
    
    # Formation profitability
    from apps.formations.models import Session
    from apps.financial.models import Invoice
    
    formation_sessions = Session.objects.filter(
        start_date__gte=date_from,
        start_date__lte=date_to,
        status='terminee'
    ).select_related('formation')
    
    formation_profitability = []
    for session in formation_sessions:
        # Revenue from invoices
        revenue = Invoice.objects.filter(
            formation_session=session,
            status__in=['emise', 'partiellement_payee', 'payee']
        ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
        
        # Direct costs (simplified calculation)
        trainer_cost = session.trainer.daily_rate if session.trainer else Decimal('0.00')
        room_cost = session.room.daily_rate if session.room else Decimal('0.00')
        
        total_cost = trainer_cost + room_cost
        margin = revenue - total_cost
        margin_percent = (margin / revenue * 100) if revenue > 0 else Decimal('0.00')
        
        formation_profitability.append({
            'session': session,
            'revenue': revenue,
            'cost': total_cost,
            'margin': margin,
            'margin_percent': margin_percent
        })
    
    # Project profitability
    from apps.etudes.models import StudyProject
    
    completed_projects = StudyProject.objects.filter(
        actual_end_date__gte=date_from,
        actual_end_date__lte=date_to,
        status='termine'
    )
    
    project_profitability = []
    for project in completed_projects:
        revenue = project.total_invoiced
        cost = project.actual_cost
        margin = revenue - cost
        margin_percent = (margin / revenue * 100) if revenue > 0 else Decimal('0.00')
        
        project_profitability.append({
            'project': project,
            'revenue': revenue,
            'cost': cost,
            'margin': margin,
            'margin_percent': margin_percent
        })
    
    context = {
        'form': form,
        'date_from': date_from,
        'date_to': date_to,
        'formation_profitability': formation_profitability,
        'project_profitability': project_profitability,
    }
    
    return render(request, 'reporting/profitability_report.html', context)

# Operational Reports

@login_required
def operational_reports_view(request):
    """Operational reports menu"""
    if request.method == 'POST':
        form = OperationalReportForm(request.POST)
        if form.is_valid():
            report_type = form.cleaned_data['report_type']
            return redirect(f'reporting:{report_type}_report')
    else:
        form = OperationalReportForm()
    
    context = {
        'form': form,
    }
    return render(request, 'reporting/operational_reports.html', context)

@login_required
def sessions_report_view(request):
    """Training sessions report"""
    form = ReportParametersForm(request.GET)
    
    if form.is_valid():
        date_from = form.cleaned_data['date_from']
        date_to = form.cleaned_data['date_to']
    else:
        today = timezone.now().date()
        date_from = today.replace(day=1)
        date_to = today
    
    from apps.formations.models import Session, Enrollment
    
    # Sessions in period
    sessions = Session.objects.filter(
        start_date__gte=date_from,
        start_date__lte=date_to
    ).select_related('formation', 'trainer', 'room')
    
    # Session statistics
    total_sessions = sessions.count()
    completed_sessions = sessions.filter(status='terminee').count()
    cancelled_sessions = sessions.filter(status='annulee').count()
    
    completion_rate = (completed_sessions / total_sessions * 100) if total_sessions > 0 else 0
    
    # Enrollment statistics
    enrollments = Enrollment.objects.filter(
        session__in=sessions
    )
    
    total_enrollments = enrollments.count()
    present_participants = enrollments.filter(status='presente').count()
    
    attendance_rate = (present_participants / total_enrollments * 100) if total_enrollments > 0 else 0
    
    # Sessions by status
    sessions_by_status = sessions.values('status').annotate(
        count=Count('id')
    ).order_by('status')
    
    # Sessions by formation
    sessions_by_formation = sessions.values('formation__name').annotate(
        count=Count('id'),
        total_participants=Count('enrollment')
    ).order_by('-count')[:10]
    
    # Trainer utilization
    trainer_utilization = sessions.values('trainer__user__first_name', 'trainer__user__last_name').annotate(
        session_count=Count('id'),
        total_participants=Count('enrollment')
    ).order_by('-session_count')[:10]
    
    context = {
        'form': form,
        'date_from': date_from,
        'date_to': date_to,
        'total_sessions': total_sessions,
        'completed_sessions': completed_sessions,
        'cancelled_sessions': cancelled_sessions,
        'completion_rate': completion_rate,
        'total_enrollments': total_enrollments,
        'present_participants': present_participants,
        'attendance_rate': attendance_rate,
        'sessions_by_status': sessions_by_status,
        'sessions_by_formation': sessions_by_formation,
        'trainer_utilization': trainer_utilization,
    }
    
    return render(request, 'reporting/sessions_report.html', context)

@login_required
def projects_report_view(request):
    """Study projects report"""
    form = ReportParametersForm(request.GET)
    
    if form.is_valid():
        date_from = form.cleaned_data['date_from']
        date_to = form.cleaned_data['date_to']
    else:
        today = timezone.now().date()
        date_from = today.replace(day=1)
        date_to = today
    
    from apps.etudes.models import StudyProject, ProjectPhase
    
    # Projects in period
    projects = StudyProject.objects.filter(
        start_date__gte=date_from,
        start_date__lte=date_to
    ).select_related('client', 'project_manager', 'study_type')
    
    # Project statistics
    total_projects = projects.count()
    completed_projects = projects.filter(status='termine').count()
    active_projects = projects.filter(status='en_cours').count()
    
    completion_rate = (completed_projects / total_projects * 100) if total_projects > 0 else 0
    
    # Projects by status
    projects_by_status = projects.values('status').annotate(
        count=Count('id')
    ).order_by('status')
    
    # Projects by type
    projects_by_type = projects.values('study_type__name').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Engineer workload
    from apps.etudes.models import ProjectTeam
    engineer_workload = ProjectTeam.objects.filter(
        project__in=projects,
        is_active=True
    ).values('engineer__user__first_name', 'engineer__user__last_name').annotate(
        project_count=Count('project', distinct=True)
    ).order_by('-project_count')[:10]
    
    # Average project duration
    completed_with_dates = projects.filter(
        status='termine',
        actual_end_date__isnull=False
    )
    
    avg_duration = None
    if completed_with_dates.exists():
        total_days = sum(
            (project.actual_end_date - project.start_date).days
            for project in completed_with_dates
        )
        avg_duration = total_days / completed_with_dates.count()
    
    context = {
        'form': form,
        'date_from': date_from,
        'date_to': date_to,
        'total_projects': total_projects,
        'completed_projects': completed_projects,
        'active_projects': active_projects,
        'completion_rate': completion_rate,
        'projects_by_status': projects_by_status,
        'projects_by_type': projects_by_type,
        'engineer_workload': engineer_workload,
        'avg_duration': avg_duration,
    }
    
    return render(request, 'reporting/projects_report.html', context)

@login_required
def resources_report_view(request):
    """Resource utilization report"""
    from apps.resources.models import Trainer, Engineer, Equipment
    from apps.formations.models import Session
    from apps.etudes.models import ProjectTeam
    
    today = timezone.now().date()
    current_month = today.replace(day=1)
    
    # Trainer utilization
    trainers = Trainer.objects.filter(is_active=True).annotate(
        monthly_sessions=Count('session', filter=Q(
            session__start_date__gte=current_month,
            session__status__in=['confirmee', 'en_cours', 'terminee']
        ))
    )
    
    # Engineer utilization
    engineers = Engineer.objects.filter(is_active=True).annotate(
        active_projects=Count('projectteam', filter=Q(
            projectteam__is_active=True,
            projectteam__project__status='en_cours'
        ))
    )
    
    # Equipment status
    equipment_status = Equipment.objects.filter(is_active=True).values('status').annotate(
        count=Count('id')
    ).order_by('status')
    
    # Maintenance alerts
    maintenance_due = Equipment.objects.filter(
        next_maintenance_date__lte=today + timedelta(days=30),
        is_active=True
    ).count()
    
    context = {
        'trainers': trainers,
        'engineers': engineers,
        'equipment_status': equipment_status,
        'maintenance_due': maintenance_due,
    }
    
    return render(request, 'reporting/resources_report.html', context)

@login_required
def performance_report_view(request):
    """Performance indicators report"""
    today = timezone.now().date()
    current_month = today.replace(day=1)
    last_month = (current_month - timedelta(days=1)).replace(day=1)
    
    # Formation performance
    from apps.formations.models import Session, Enrollment
    
    current_sessions = Session.objects.filter(
        start_date__gte=current_month,
        status='terminee'
    )
    
    last_month_sessions = Session.objects.filter(
        start_date__gte=last_month,
        start_date__lt=current_month,
        status='terminee'
    )
    
    # Attendance rates
    current_attendance = Enrollment.objects.filter(
        session__in=current_sessions
    ).aggregate(
        total=Count('id'),
        present=Count('id', filter=Q(status='presente'))
    )
    
    current_attendance_rate = (
        current_attendance['present'] / current_attendance['total'] * 100
        if current_attendance['total'] > 0 else 0
    )
    
    # Project performance
    from apps.etudes.models import StudyProject
    
    on_time_projects = StudyProject.objects.filter(
        status='termine',
        actual_end_date__lte=F('planned_end_date')
    ).count()
    
    total_completed = StudyProject.objects.filter(status='termine').count()
    
    on_time_rate = (on_time_projects / total_completed * 100) if total_completed > 0 else 0
    
    context = {
        'current_sessions_count': current_sessions.count(),
        'last_month_sessions_count': last_month_sessions.count(),
        'current_attendance_rate': current_attendance_rate,
        'on_time_rate': on_time_rate,
        'total_completed_projects': total_completed,
    }
    
    return render(request, 'reporting/performance_report.html', context)

# Client Reports

@login_required
def client_reports_view(request):
    """Client reports menu"""
    context = {}
    return render(request, 'reporting/client_reports.html', context)

@login_required
def client_analysis_view(request):
    """Client analysis report"""
    from apps.clients.models import Client
    from apps.financial.models import Invoice
    
    # Top clients by revenue
    top_clients = Client.objects.annotate(
        total_revenue=Sum('invoice__total_amount', filter=Q(
            invoice__status__in=['emise', 'partiellement_payee', 'payee']
        )),
        invoice_count=Count('invoice')
    ).filter(total_revenue__isnull=False).order_by('-total_revenue')[:20]
    
    # Client acquisition trend
    monthly_new_clients = Client.objects.extra(
        select={'month': "strftime('%%Y-%%m', created_at)"}
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')[-12:]  # Last 12 months
    
    # Client types distribution
    client_types = Client.objects.values('client_type').annotate(
        count=Count('id')
    ).order_by('client_type')
    
    context = {
        'top_clients': top_clients,
        'monthly_new_clients': monthly_new_clients,
        'client_types': client_types,
    }
    
    return render(request, 'reporting/client_analysis.html', context)

@login_required
def client_satisfaction_view(request):
    """Client satisfaction report (placeholder)"""
    # This would integrate with a satisfaction survey system
    context = {
        'message': 'Module de satisfaction client à implémenter'
    }
    return render(request, 'reporting/client_satisfaction.html', context)

# KPI Management

@login_required
def kpi_dashboard_view(request):
    """KPI dashboard"""
    # Get latest KPI values
    latest_kpis = KPIValue.objects.select_related('kpi').filter(
        kpi__is_active=True
    ).order_by('kpi', '-period_end').distinct('kpi')
    
    # Group by category
    kpis_by_category = {}
    for kpi_value in latest_kpis:
        category = kpi_value.kpi.category
        if category not in kpis_by_category:
            kpis_by_category[category] = []
        kpis_by_category[category].append(kpi_value)
    
    context = {
        'kpis_by_category': kpis_by_category,
    }
    
    return render(request, 'reporting/kpi_dashboard.html', context)

@login_required
def kpi_definition_list_view(request):
    """List KPI definitions"""
    kpis = KPIDefinition.objects.all().order_by('category', 'name')
    
    paginator = Paginator(kpis, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'reporting/kpi_definition_list.html', context)

@login_required
def kpi_definition_create_view(request):
    """Create KPI definition"""
    if request.method == 'POST':
        form = KPIDefinitionForm(request.POST)
        if form.is_valid():
            kpi = form.save(commit=False)
            kpi.created_by = request.user
            kpi.save()
            messages.success(request, f'KPI {kpi.name} créé avec succès!')
            return redirect('reporting:kpi_definition_detail', kpi_id=kpi.id)
    else:
        form = KPIDefinitionForm()
    
    return render(request, 'reporting/kpi_definition_form.html', {
        'form': form,
        'title': 'Nouveau KPI'
    })

@login_required
def kpi_definition_detail_view(request, kpi_id):
    """View KPI definition details"""
    kpi = get_object_or_404(KPIDefinition, id=kpi_id)
    
    # Get recent values
    recent_values = kpi.values.order_by('-period_end')[:20]
    
    context = {
        'kpi': kpi,
        'recent_values': recent_values,
    }
    return render(request, 'reporting/kpi_definition_detail.html', context)

@login_required
def kpi_definition_edit_view(request, kpi_id):
    """Edit KPI definition"""
    kpi = get_object_or_404(KPIDefinition, id=kpi_id)
    
    if request.method == 'POST':
        form = KPIDefinitionForm(request.POST, instance=kpi)
        if form.is_valid():
            form.save()
            messages.success(request, 'KPI mis à jour avec succès!')
            return redirect('reporting:kpi_definition_detail', kpi_id=kpi.id)
    else:
        form = KPIDefinitionForm(instance=kpi)
    
    return render(request, 'reporting/kpi_definition_form.html', {
        'form': form,
        'kpi': kpi,
        'title': f'Modifier {kpi.name}'
    })

@login_required
@require_http_methods(["POST"])
def kpi_definition_delete_view(request, kpi_id):
    """Delete KPI definition"""
    kpi = get_object_or_404(KPIDefinition, id=kpi_id)
    kpi_name = kpi.name
    kpi.delete()
    messages.success(request, f'KPI {kpi_name} supprimé avec succès!')
    return redirect('reporting:kpi_definition_list')

# Dashboard Management

@login_required
def dashboard_list_view(request):
    """List custom dashboards"""
    dashboards = Dashboard.objects.filter(
        Q(owner=request.user) | Q(is_shared=True)
    ).order_by('name')
    
    context = {
        'dashboards': dashboards,
    }
    return render(request, 'reporting/dashboard_list.html', context)

@login_required
def dashboard_create_view(request):
    """Create custom dashboard"""
    if request.method == 'POST':
        form = DashboardForm(request.POST)
        if form.is_valid():
            dashboard = form.save(commit=False)
            dashboard.owner = request.user
            dashboard.save()
            messages.success(request, f'Tableau de bord {dashboard.name} créé avec succès!')
            return redirect('reporting:dashboard_view', dashboard_id=dashboard.id)
    else:
        form = DashboardForm()
    
    return render(request, 'reporting/dashboard_form.html', {
        'form': form,
        'title': 'Nouveau Tableau de Bord'
    })

@login_required
def dashboard_view(request, dashboard_id):
    """View custom dashboard"""
    dashboard = get_object_or_404(Dashboard, id=dashboard_id)
    
    # Check access permissions
    if dashboard.owner != request.user and not dashboard.is_shared:
        messages.error(request, 'Accès non autorisé à ce tableau de bord.')
        return redirect('reporting:dashboard_list')
    
    context = {
        'dashboard': dashboard,
    }
    return render(request, 'reporting/dashboard_view.html', context)

@login_required
def dashboard_edit_view(request, dashboard_id):
    """Edit custom dashboard"""
    dashboard = get_object_or_404(Dashboard, id=dashboard_id, owner=request.user)
    
    if request.method == 'POST':
        form = DashboardForm(request.POST, instance=dashboard)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tableau de bord mis à jour avec succès!')
            return redirect('reporting:dashboard_view', dashboard_id=dashboard.id)
    else:
        form = DashboardForm(instance=dashboard)
    
    return render(request, 'reporting/dashboard_form.html', {
        'form': form,
        'dashboard': dashboard,
        'title': f'Modifier {dashboard.name}'
    })

@login_required
@require_http_methods(["POST"])
def dashboard_delete_view(request, dashboard_id):
    """Delete custom dashboard"""
    dashboard = get_object_or_404(Dashboard, id=dashboard_id, owner=request.user)
    dashboard_name = dashboard.name
    dashboard.delete()
    messages.success(request, f'Tableau de bord {dashboard_name} supprimé avec succès!')
    return redirect('reporting:dashboard_list')

# Report Templates (placeholder implementations)

@login_required
def report_template_list_view(request):
    """List report templates"""
    templates = ReportTemplate.objects.filter(is_active=True).order_by('report_type', 'name')
    
    context = {
        'templates': templates,
    }
    return render(request, 'reporting/report_template_list.html', context)

@login_required
def report_template_create_view(request):
    """Create report template (placeholder)"""
    context = {
        'message': 'Création de modèles de rapport à implémenter'
    }
    return render(request, 'reporting/report_template_form.html', context)

@login_required
def report_template_detail_view(request, template_id):
    """View report template details"""
    template = get_object_or_404(ReportTemplate, id=template_id)
    
    context = {
        'template': template,
    }
    return render(request, 'reporting/report_template_detail.html', context)

@login_required
def report_template_edit_view(request, template_id):
    """Edit report template (placeholder)"""
    template = get_object_or_404(ReportTemplate, id=template_id)
    
    context = {
        'template': template,
        'message': 'Édition de modèles de rapport à implémenter'
    }
    return render(request, 'reporting/report_template_form.html', context)

@login_required
def report_template_execute_view(request, template_id):
    """Execute report template (placeholder)"""
    template = get_object_or_404(ReportTemplate, id=template_id)
    
    context = {
        'template': template,
        'message': 'Exécution de modèles de rapport à implémenter'
    }
    return render(request, 'reporting/report_execution.html', context)

# Export and Scheduling

@login_required
def export_report_view(request, report_type):
    """Export report (placeholder)"""
    context = {
        'report_type': report_type,
        'message': 'Export de rapport à implémenter'
    }
    return render(request, 'reporting/export_report.html', context)

@login_required
def schedule_report_view(request):
    """Schedule report (placeholder)"""
    if request.method == 'POST':
        form = ReportScheduleForm(request.POST)
        if form.is_valid():
            messages.success(request, 'Rapport programmé avec succès!')
            return redirect('reporting:dashboard')
    else:
        form = ReportScheduleForm()
    
    context = {
        'form': form,
    }
    return render(request, 'reporting/schedule_report.html', context)

@login_required
def report_execution_list_view(request):
    """List report executions"""
    executions = ReportExecution.objects.select_related('template').order_by('-start_time')
    
    paginator = Paginator(executions, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'reporting/report_execution_list.html', context)

@login_required
def report_execution_detail_view(request, execution_id):
    """View report execution details"""
    execution = get_object_or_404(ReportExecution, id=execution_id)
    
    context = {
        'execution': execution,
    }
    return render(request, 'reporting/report_execution_detail.html', context)

# AJAX API Views

@login_required
def kpi_values_api(request):
    """Get KPI values for charts"""
    kpi_id = request.GET.get('kpi_id')
    period = request.GET.get('period', '30')  # days
    
    if not kpi_id:
        return JsonResponse({'error': 'KPI ID required'})
    
    try:
        kpi = KPIDefinition.objects.get(id=kpi_id)
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=int(period))
        
        values = KPIValue.objects.filter(
            kpi=kpi,
            period_end__gte=start_date,
            period_end__lte=end_date
        ).order_by('period_end').values('period_end', 'value', 'status')
        
        return JsonResponse({
            'kpi_name': kpi.name,
            'values': list(values)
        })
    except KPIDefinition.DoesNotExist:
        return JsonResponse({'error': 'KPI not found'})

@login_required
def chart_data_api(request, chart_type):
    """Get chart data for various report types"""
    if chart_type == 'revenue_trend':
        # Monthly revenue trend
        from apps.financial.models import Invoice
        
        end_date = timezone.now().date()
        start_date = end_date.replace(day=1) - timedelta(days=365)  # Last 12 months
        
        monthly_revenue = Invoice.objects.filter(
            date_issued__gte=start_date,
            status__in=['emise', 'partiellement_payee', 'payee']
        ).extra(
            select={'month': "strftime('%%Y-%%m', date_issued)"}
        ).values('month').annotate(
            total=Sum('total_amount')
        ).order_by('month')
        
        return JsonResponse({
            'labels': [item['month'] for item in monthly_revenue],
            'data': [float(item['total']) for item in monthly_revenue]
        })
    
    elif chart_type == 'division_revenue':
        # Revenue by division
        from apps.financial.models import Invoice
        
        today = timezone.now().date()
        current_month = today.replace(day=1)
        
        division_revenue = Invoice.objects.filter(
            date_issued__gte=current_month,
            status__in=['emise', 'partiellement_payee', 'payee']
        ).values('invoice_type').annotate(
            total=Sum('total_amount')
        ).order_by('invoice_type')
        
        return JsonResponse({
            'labels': [item['invoice_type'].title() for item in division_revenue],
            'data': [float(item['total']) for item in division_revenue]
        })
    
    return JsonResponse({'error': 'Chart type not supported'})

@login_required
def dashboard_widgets_api(request, dashboard_id):
    """Get widget data for custom dashboard"""
    dashboard = get_object_or_404(Dashboard, id=dashboard_id)
    
    # Check access permissions
    if dashboard.owner != request.user and not dashboard.is_shared:
        return JsonResponse({'error': 'Access denied'})
    
    # Return widget configuration and data
    return JsonResponse({
        'widgets': dashboard.widgets,
        'layout': dashboard.layout
    })