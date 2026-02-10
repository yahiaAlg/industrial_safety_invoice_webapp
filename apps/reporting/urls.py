"""
URLs for reporting and analytics
"""
from django.urls import path
from . import views

app_name = 'reporting'

urlpatterns = [
    # Main reporting dashboard
    path('', views.reporting_dashboard_view, name='dashboard'),
    
    # Financial reports
    path('financial/', views.financial_reports_view, name='financial_reports'),
    path('financial/revenue/', views.revenue_report_view, name='revenue_report'),
    path('financial/expenses/', views.expense_report_view, name='expense_report'),
    path('financial/margin/', views.margin_analysis_view, name='margin_analysis'),
    path('financial/cash-flow/', views.cash_flow_report_view, name='cash_flow_report'),
    path('financial/receivables/', views.receivables_report_view, name='receivables_report'),
    path('financial/profitability/', views.profitability_report_view, name='profitability_report'),
    
    # Operational reports
    path('operational/', views.operational_reports_view, name='operational_reports'),
    path('operational/sessions/', views.sessions_report_view, name='sessions_report'),
    path('operational/projects/', views.projects_report_view, name='projects_report'),
    path('operational/resources/', views.resources_report_view, name='resources_report'),
    path('operational/performance/', views.performance_report_view, name='performance_report'),
    
    # Client reports
    path('clients/', views.client_reports_view, name='client_reports'),
    path('clients/analysis/', views.client_analysis_view, name='client_analysis'),
    path('clients/satisfaction/', views.client_satisfaction_view, name='client_satisfaction'),
    
    # KPI management
    path('kpis/', views.kpi_dashboard_view, name='kpi_dashboard'),
    path('kpis/definitions/', views.kpi_definition_list_view, name='kpi_definition_list'),
    path('kpis/definitions/create/', views.kpi_definition_create_view, name='kpi_definition_create'),
    path('kpis/definitions/<int:kpi_id>/', views.kpi_definition_detail_view, name='kpi_definition_detail'),
    path('kpis/definitions/<int:kpi_id>/edit/', views.kpi_definition_edit_view, name='kpi_definition_edit'),
    path('kpis/definitions/<int:kpi_id>/delete/', views.kpi_definition_delete_view, name='kpi_definition_delete'),
    
    # Custom dashboards
    path('dashboards/', views.dashboard_list_view, name='dashboard_list'),
    path('dashboards/create/', views.dashboard_create_view, name='dashboard_create'),
    path('dashboards/<int:dashboard_id>/', views.dashboard_view, name='dashboard_view'),
    path('dashboards/<int:dashboard_id>/edit/', views.dashboard_edit_view, name='dashboard_edit'),
    path('dashboards/<int:dashboard_id>/delete/', views.dashboard_delete_view, name='dashboard_delete'),
    
    # Report templates
    path('templates/', views.report_template_list_view, name='report_template_list'),
    path('templates/create/', views.report_template_create_view, name='report_template_create'),
    path('templates/<int:template_id>/', views.report_template_detail_view, name='report_template_detail'),
    path('templates/<int:template_id>/edit/', views.report_template_edit_view, name='report_template_edit'),
    path('templates/<int:template_id>/execute/', views.report_template_execute_view, name='report_template_execute'),
    
    # Export and scheduling
    path('export/<str:report_type>/', views.export_report_view, name='export_report'),
    path('schedule/', views.schedule_report_view, name='schedule_report'),
    path('executions/', views.report_execution_list_view, name='report_execution_list'),
    path('executions/<int:execution_id>/', views.report_execution_detail_view, name='report_execution_detail'),
    
    # AJAX endpoints
    path('api/kpi-values/', views.kpi_values_api, name='kpi_values_api'),
    path('api/chart-data/<str:chart_type>/', views.chart_data_api, name='chart_data_api'),
    path('api/dashboard-widgets/<int:dashboard_id>/', views.dashboard_widgets_api, name='dashboard_widgets_api'),
]