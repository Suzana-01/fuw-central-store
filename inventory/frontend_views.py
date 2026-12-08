from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Sum, Count, F
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .models import User, Department, Supplier, Category, Item, Requisition, RequisitionItem, StockLedger


def sign_in(request):
    if request.user.is_authenticated:
        return redirect("store_dashboard")
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("store_dashboard")
    return render(request, "inventory/login.html", {"form": form})


@login_required
def dashboard(request):
    context = {
        "items_count": Item.objects.count(),
        "departments_count": Department.objects.count(),
        "suppliers_count": Supplier.objects.count(),
        "pending_count": Requisition.objects.filter(status="Pending").count(),
        "low_stock": Item.objects.filter(current_stock__lte=models_f("reorder_level")).order_by("current_stock")[:6],
        "recent_transactions": StockLedger.objects.select_related("item", "recorded_by").order_by("-transaction_date")[:8],
        "recent_requisitions": Requisition.objects.select_related("dept", "requested_by").order_by("-req_date", "-id")[:6],
    }
    return render(request, "inventory/dashboard.html", context)


def models_f(name):
    from django.db.models import F
    return F(name)


@login_required
def inventory_list(request):
    items = Item.objects.select_related("category").order_by("item_name")
    query = request.GET.get("q", "").strip()
    if query:
        items = items.filter(item_name__icontains=query)
    return render(request, "inventory/inventory.html", {"items": items, "query": query})


@login_required
def requisitions_list(request):
    requisitions = Requisition.objects.select_related("dept", "requested_by").order_by("-req_date", "-id")
    return render(request, "inventory/requisitions.html", {"requisitions": requisitions, "can_review": request.user.is_superuser or "bursar" in (request.user.job_title or "").lower()})


@login_required
def create_requisition(request):
    if request.method == "POST":
        department_id = request.POST.get("department")
        item_ids = request.POST.getlist("item")
        quantities = request.POST.getlist("quantity")
        department = get_object_or_404(Department, pk=department_id)
        if request.user.role not in ("HOD", "Clerk", "Procurement", "SysAdmin"):
            return HttpResponseForbidden("Your role cannot submit requisitions.")
        selected = []
        for item_id, qty in zip(item_ids, quantities):
            try:
                quantity = int(qty)
            except (TypeError, ValueError):
                quantity = 0
            if quantity > 0:
                selected.append((get_object_or_404(Item, pk=item_id), quantity))
        if not selected:
            messages.error(request, "Add at least one item with a quantity greater than zero.")
        else:
            req = Requisition.objects.create(dept=department, requested_by=request.user)
            RequisitionItem.objects.bulk_create([RequisitionItem(requisition=req, item=item, qty_requested=qty) for item, qty in selected])
            messages.success(request, f"Requisition REQ-{req.id} submitted for approval.")
            return redirect("store_requisitions")
    return render(request, "inventory/requisition_form.html", {
        "departments": Department.objects.order_by("dept_name"),
        "items": Item.objects.order_by("item_name"),
    })


@login_required
def review_requisition(request, req_id, decision):
    if request.method != "POST":
        return redirect("store_requisitions")
    if not (request.user.is_superuser or "bursar" in (request.user.job_title or "").lower()):
        return HttpResponseForbidden("Only the Bursar/Bursary-authorised approver can review requisitions.")
    req = get_object_or_404(Requisition, pk=req_id)
    if req.status != "Pending":
        messages.error(request, "Only pending requisitions can be reviewed.")
    elif decision == "approve":
        req.status = "Approved"
        req.save(update_fields=["status"])
        messages.success(request, f"REQ-{req.id} approved.")
    elif decision == "reject":
        req.status = "Rejected"
        req.save(update_fields=["status"])
        messages.success(request, f"REQ-{req.id} rejected.")
    return redirect("store_requisitions")


@login_required
def receiving(request):
    if request.method == "POST":
        if request.user.role not in ("StoreManager", "StoreKeeper", "SysAdmin", "Procurement"):
            return HttpResponseForbidden("You do not have permission to record goods received.")
        item = get_object_or_404(Item, pk=request.POST.get("item"))
        try:
            quantity = int(request.POST.get("quantity", "0"))
        except ValueError:
            quantity = 0
        reference = request.POST.get("reference", "").strip()
        if quantity <= 0:
            messages.error(request, "Quantity must be greater than zero.")
        else:
            StockLedger.objects.create(item=item, transaction_type="IN", reference_id=reference or "GOODS-RECEIVED", quantity=quantity, recorded_by=request.user)
            messages.success(request, f"Received {quantity} {item.unit_of_measure} of {item.item_name}. Stock updated.")
            return redirect("store_receiving")
    return render(request, "inventory/receiving.html", {"items": Item.objects.order_by("item_name"), "receipts": StockLedger.objects.filter(transaction_type="IN").select_related("item", "recorded_by").order_by("-transaction_date")[:30]})


@login_required
def issue_vouchers(request):
    approved = Requisition.objects.filter(status="Approved").select_related("dept", "requested_by").prefetch_related("requisitionitem_set__item").order_by("-req_date")
    fulfilled = Requisition.objects.filter(status="Fulfilled").select_related("dept", "requested_by").order_by("-req_date")[:30]
    return render(request, "inventory/issue_vouchers.html", {"approved": approved, "fulfilled": fulfilled})


@login_required
def ledger(request):
    entries = StockLedger.objects.select_related("item", "recorded_by").order_by("-transaction_date")
    return render(request, "inventory/ledger.html", {"entries": entries[:150]})


@login_required
def reports(request):
    return render(request, "inventory/reports.html", {
        "total_items": Item.objects.count(),
        "stock_value": sum((i.unit_price * i.current_stock for i in Item.objects.all()), Decimal("0")),
        "pending": Requisition.objects.filter(status="Pending").count(),
        "approved": Requisition.objects.filter(status="Approved").count(),
        "fulfilled": Requisition.objects.filter(status="Fulfilled").count(),
        "low_stock": Item.objects.filter(current_stock__lte=F("reorder_level")).annotate(shortfall=F("reorder_level") - F("current_stock")).order_by("current_stock"),
    })
