from django.contrib import admin
from django.core.exceptions import ValidationError

# Register your models here.

from django.contrib import admin
from .models import (
    User,
    Department,
    Supplier,
    Category,
    Item,
    Requisition,
    RequisitionItem,
    StockLedger,
)

admin.site.register(User)
admin.site.register(Department)
admin.site.register(Supplier)
admin.site.register(Category)
admin.site.register(Item)
admin.site.register(Requisition)
admin.site.register(RequisitionItem)
admin.site.register(StockLedger)
