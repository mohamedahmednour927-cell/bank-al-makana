from django.db import models
from django.contrib.auth.models import User
import random

# توليد رقم حساب عشوائي من 7 أرقام
def generate_account_number():
    return str(random.randint(1000000, 9999999))

# موديل الحساب البنكي
class Account(models.Model):
    # كل مستخدم عندو حساب واحد بس
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # رقم الحساب، ما بيتكرر
    account_number = models.CharField(max_length=7, unique=True, default=generate_account_number)
    # الرصيد، بيبدأ بـ 1000 للتجربة
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=1000)
        # الرقم السري للتحويل، 4 أرقام
    pin = models.CharField(max_length=4, null=True, blank=True)
    # شكل الحساب لما يظهر في لوحة التحكم
    def __str__(self):
        return f"{self.user.username} - {self.account_number}"


# موديل تسجيل كل تحويلة
class Transaction(models.Model):
    # الحساب الحول منو
    sender = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='sent')
    # الحساب الاستلم
    receiver = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='received')
    # مبلغ التحويل
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    # زمن التحويل، بيتسجل براهو
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender} -> {self.receiver}: {self.amount}"

# موديل شحن الرصيد والكهرباء
class ServicePayment(models.Model):
    # الحساب الدفع
    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    # نوع الخدمة: رصيد أو كهرباء
    service = models.CharField(max_length=20)
    # رقم التلفون أو رقم العداد
    number = models.CharField(max_length=20)
    # مبلغ الدفع
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    # زمن الدفع
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.service} - {self.number}: {self.amount}"