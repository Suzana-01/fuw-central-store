from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import Requisition, RequisitionItem, StockLedger, Item


@login_required
def fulfill_requisition(request, req_id):
    if request.method != "POST":
        return redirect("store_issue_vouchers")

    if request.user.role not in ("StoreManager", "StoreKeeper", "SysAdmin"):
        messages.error(request, "You do not have permission to issue items.")
        return redirect("store_issue_vouchers")

    with transaction.atomic():
        requisition = get_object_or_404(
            Requisition.objects.select_for_update(), id=req_id
        )
        if requisition.status != "Approved":
            messages.error(request, "Only approved requisitions can be fulfilled.")
            return redirect("store_issue_vouchers")

        req_items = list(
            RequisitionItem.objects.filter(requisition=requisition).select_related("item")
        )
        locked_items = {
            item.pk: item
            for item in Item.objects.select_for_update().filter(
                pk__in=[line.item_id for line in req_items]
            )
        }

        for line in req_items:
            item = locked_items[line.item_id]
            if line.qty_requested <= 0 or item.current_stock < line.qty_requested:
                messages.error(
                    request,
                    f"Insufficient or invalid quantity for {item.item_name}. "
                    f"Available: {item.current_stock}",
                )
                return redirect("store_issue_vouchers")

        for line in req_items:
            StockLedger.objects.create(
                item=locked_items[line.item_id],
                transaction_type="OUT",
                reference_id=f"REQ-{requisition.id}",
                quantity=line.qty_requested,
                recorded_by=request.user,
            )

        requisition.status = "Fulfilled"
        requisition.save(update_fields=["status"])

    messages.success(
        request,
        f"Requisition REQ-{requisition.id} has been fulfilled and stock updated.",
    )
    return redirect("store_issue_vouchers")
