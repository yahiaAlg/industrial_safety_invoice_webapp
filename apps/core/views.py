"""
Core views for dashboard and global functionality
"""

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count, Sum, Avg
from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal

from apps.formations.models import Session, Enrollment
from apps.etudes.models import StudyProject
from apps.financial.models import Invoice, Payment, Expense
from apps.clients.models import Client, Participant
from apps.resources.models import Trainer, Engineer


@login_required
def dashboard_view(request):
    """
    Main dashboard view with key metrics and recent activities
    """
    # Date range - current month
    today = timezone.now().date()
    first_day_month = today.replace(day=1)
    last_month = first_day_month - timedelta(days=1)
    first_day_last_month = last_month.replace(day=1)

    # Revenue metrics
    current_month_revenue = Invoice.objects.filter(
        date_issued__gte=first_day_month, date_issued__lte=today
    ).aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")

    last_month_revenue = Invoice.objects.filter(
        date_issued__gte=first_day_last_month, date_issued__lt=first_day_month
    ).aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")

    # Formation metrics
    active_sessions_count = Session.objects.filter(
        status__in=["planifiee", "confirmee", "en_cours"]
    ).count()

    upcoming_sessions = Session.objects.filter(
        start_date__gte=today, start_date__lte=today + timedelta(days=7)
    ).order_by("start_date")[:5]

    # Études metrics
    active_projects_count = StudyProject.objects.filter(status="en_cours").count()

    # Financial metrics
    unpaid_invoices = Invoice.objects.filter(status="impayee")
    unpaid_amount = unpaid_invoices.aggregate(total=Sum("total_amount"))[
        "total"
    ] or Decimal("0.00")

    # Resource utilization
    total_trainers = Trainer.objects.filter(is_active=True).count()
    busy_trainers = (
        Session.objects.filter(
            start_date__gte=today,
            start_date__lte=today + timedelta(days=30),
            status__in=["confirmee", "en_cours"],
        )
        .values("trainer")
        .distinct()
        .count()
    )

    trainer_utilization = (
        (busy_trainers / total_trainers * 100) if total_trainers > 0 else 0
    )

    # Recent activities
    recent_enrollments = Enrollment.objects.select_related(
        "participant", "session", "session__formation"
    ).order_by("-created_at")[:5]

    recent_payments = Payment.objects.select_related(
        "invoice", "invoice__client"
    ).order_by("-payment_date")[:5]

    context = {
        "current_month_revenue": current_month_revenue,
        "last_month_revenue": last_month_revenue,
        "revenue_trend": "up" if current_month_revenue > last_month_revenue else "down",
        "active_sessions_count": active_sessions_count,
        "active_projects_count": active_projects_count,
        "unpaid_invoices_count": unpaid_invoices.count(),
        "unpaid_amount": unpaid_amount,
        "trainer_utilization": round(trainer_utilization, 1),
        "upcoming_sessions": upcoming_sessions,
        "recent_enrollments": recent_enrollments,
        "recent_payments": recent_payments,
    }

    return render(request, "core/dashboard.html", context)


@login_required
def global_search_view(request):
    """
    Global search across all entities
    """
    query = request.GET.get("q", "").strip()

    if not query:
        return JsonResponse({"results": []})

    results = []

    # Search clients
    clients = Client.objects.filter(
        Q(name__icontains=query)
        | Q(contact_person__icontains=query)
        | Q(email__icontains=query)
    )[:5]

    for client in clients:
        results.append(
            {
                "type": "Client",
                "title": client.name,
                "subtitle": client.contact_person or client.email,
                "url": f"/clients/{client.id}/",
            }
        )

    # Search participants
    participants = Participant.objects.filter(
        Q(first_name__icontains=query)
        | Q(last_name__icontains=query)
        | Q(email__icontains=query)
    )[:5]

    for participant in participants:
        results.append(
            {
                "type": "Participant",
                "title": participant.get_full_name(),
                "subtitle": participant.email,
                "url": f"/clients/participants/{participant.id}/",
            }
        )

    # Search sessions
    sessions = Session.objects.select_related("formation").filter(
        Q(formation__name__icontains=query) | Q(reference__icontains=query)
    )[:5]

    for session in sessions:
        results.append(
            {
                "type": "Session",
                "title": f"{session.formation.name} - {session.reference}",
                "subtitle": f"{session.start_date} - {session.get_status_display()}",
                "url": f"/formations/sessions/{session.id}/",
            }
        )

    return JsonResponse({"results": results[:20]})


@login_required
def notifications_view(request):
    """
    Get notifications for current user
    """
    notifications = []

    # Upcoming sessions (for trainers)
    if hasattr(request.user, "trainer_profile"):
        upcoming_sessions = Session.objects.filter(
            trainer=request.user.trainer_profile,
            start_date__gte=timezone.now().date(),
            start_date__lte=timezone.now().date() + timedelta(days=3),
        )

        for session in upcoming_sessions:
            notifications.append(
                {
                    "type": "session_reminder",
                    "title": f"Session à venir: {session.formation.name}",
                    "message": f'Le {session.start_date} à {session.start_time or ""}',
                    "url": f"/formations/sessions/{session.id}/",
                    "priority": "medium",
                }
            )

    # Overdue invoices (for comptable role)
    if hasattr(request.user, "profile") and request.user.profile.role in [
        "administrateur",
        "comptable",
    ]:
        overdue_invoices = Invoice.objects.filter(
            status="impayee", due_date__lt=timezone.now().date()
        ).count()

        if overdue_invoices > 0:
            notifications.append(
                {
                    "type": "overdue_invoices",
                    "title": f"{overdue_invoices} facture(s) en retard",
                    "message": "Relances nécessaires",
                    "url": "/financial/invoices/?status=impayee&overdue=true",
                    "priority": "high",
                }
            )

    return JsonResponse({"notifications": notifications})
