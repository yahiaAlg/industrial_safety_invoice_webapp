"""
Context processors for global template variables
"""

from django.conf import settings
from apps.financial.models import Invoice


def global_context(request):
    """
    Add global context variables available in all templates
    """
    context = {
        "company_name": getattr(settings, "COMPANY_NAME", ""),
        "company_address": getattr(settings, "COMPANY_ADDRESS", ""),
        "company_phone": getattr(settings, "COMPANY_PHONE", ""),
        "company_email": getattr(settings, "COMPANY_EMAIL", ""),
        "default_currency": getattr(settings, "DEFAULT_CURRENCY", "DA"),
    }

    # Add user-specific context if authenticated
    if request.user.is_authenticated:
        context.update(
            {
                "user_full_name": request.user.get_full_name() or request.user.username,
                "user_role": (
                    getattr(request.user, "profile", None).role
                    if hasattr(request.user, "profile")
                    else None
                ),
            }
        )

        # Add pending notifications count (if needed)
        try:
            pending_invoices_count = Invoice.objects.filter(status="impayee").count()
            context["pending_invoices_count"] = pending_invoices_count
        except:
            context["pending_invoices_count"] = 0

    return context
