from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Requisition, RequisitionItem, StockLedger, Item


@login_required
def fulfill_requisition(request, req_id):
    requisition = get_object_or_404(Requisition, id=req_id)

    # Security check: Only Store Managers or Store Keepers can issue items
    if request.user.role not in ["StoreManager", "StoreKeeper"]:
        messages.error(request, "You do not have permission to issue items.")
        return redirect("admin:index")

    if requisition.status != "Approved":
        messages.error(request, "Only Approved requisitions can be fulfilled.")
        return redirect("admin:index")

    req_items = RequisitionItem.objects.filter(requisition=requisition)

    # 1. Check if we have enough stock for ALL items first
    for req_item in req_items:
        if req_item.item.current_stock < req_item.qty_requested:
            messages.error(
                request,
                f"Not enough stock for {req_item.item.item_name}. Available: {req_item.item.current_stock}",
            )
            return redirect("admin:index")

    # 2. If we have stock, deduct it and log to ledger
    for req_item in req_items:
        StockLedger.objects.create(
            item=req_item.item,
            transaction_type="OUT",
            reference_id=f"REQ-{requisition.id}",
            quantity=req_item.qty_requested,
            recorded_by=request.user,
        )

    # 3. Update requisition status
    requisition.status = "Fulfilled"
    requisition.save()

    messages.success(
        request,
        f"Requisition REQ-{requisition.id} has been successfully fulfilled and stock updated.",
    )
    return redirect("admin:index")
