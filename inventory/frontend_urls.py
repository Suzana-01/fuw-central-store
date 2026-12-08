from django.urls import path
from django.contrib.auth.views import LogoutView
from . import frontend_views as views

urlpatterns = [
    path("", views.dashboard, name="store_dashboard"),
    path("login/", views.sign_in, name="store_login"),
    path("logout/", LogoutView.as_view(next_page="store_login"), name="store_logout"),
    path("inventory/", views.inventory_list, name="store_inventory"),
    path("requisitions/", views.requisitions_list, name="store_requisitions"),
    path("requisitions/new/", views.create_requisition, name="store_requisition_new"),
    path("requisitions/<int:req_id>/<str:decision>/", views.review_requisition, name="store_requisition_review"),
    path("receiving/", views.receiving, name="store_receiving"),
    path("issue-vouchers/", views.issue_vouchers, name="store_issue_vouchers"),
    path("ledger/", views.ledger, name="store_ledger"),
    path("reports/", views.reports, name="store_reports"),
]
