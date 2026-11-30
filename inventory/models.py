from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError


# 1. Custom User Model
class User(AbstractUser):
    ROLE_CHOICES = (
        ("SysAdmin", "System Admin"),
        ("StoreManager", "Store Manager"),
        ("StoreKeeper", "Store Keeper"),
        ("Clerk", "Clerk"),
        ("Procurement", "Procurement"),
        ("HOD", "HOD"),
        ("Auditor", "Auditor"),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="Clerk")
    job_title = models.CharField(max_length=100, blank=True, null=True)


class Department(models.Model):
    dept_name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.dept_name


class Supplier(models.Model):
    name = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.name


class Category(models.Model):
    category_name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.category_name


# 2. Updated Item Model (Prevents Negative Stock)
class Item(models.Model):
    item_name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    unit_of_measure = models.CharField(max_length=20)
    current_stock = models.IntegerField(default=0)
    reorder_level = models.IntegerField(default=10)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def clean(self):
        # Q4.4 Validation: Prevent negative stock
        if self.current_stock < 0:
            raise ValidationError("Stock quantity cannot be negative.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.item_name


class Requisition(models.Model):
    STATUS_CHOICES = (
        ("Pending", "Pending"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
        ("Fulfilled", "Fulfilled"),
    )
    dept = models.ForeignKey(Department, on_delete=models.CASCADE)
    requested_by = models.ForeignKey(User, on_delete=models.CASCADE)
    req_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")

    def __str__(self):
        return f"REQ-{self.id}"


class RequisitionItem(models.Model):
    requisition = models.ForeignKey(Requisition, on_delete=models.CASCADE)
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    qty_requested = models.IntegerField()

    def __str__(self):
        return f"{self.item.item_name} - {self.qty_requested}"


# 3. Updated StockLedger Model (Automates Stock Updates)
class StockLedger(models.Model):
    TRANSACTION_TYPES = (("IN", "IN"), ("OUT", "OUT"), ("ADJUSTMENT", "ADJUSTMENT"))
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    transaction_type = models.CharField(max_length=15, choices=TRANSACTION_TYPES)
    reference_id = models.CharField(max_length=50, blank=True)
    quantity = models.IntegerField()
    transaction_date = models.DateTimeField(auto_now_add=True)
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def save(self, *args, **kwargs):
        # Q4.4: Automate the ledger updates
        if not self.pk:  # Only run on first creation
            if self.transaction_type == "IN":
                self.item.current_stock += self.quantity
            elif self.transaction_type == "OUT":
                self.item.current_stock -= self.quantity
            elif self.transaction_type == "ADJUSTMENT":
                self.item.current_stock = self.quantity

            self.item.save()  # Save the new stock level to the Item table

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.transaction_type} - {self.item.item_name} - {self.quantity}"
