from django.shortcuts import render, redirect
# from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .models import Account
from .forms import RegisterForm

# صفحة فتح حساب جديد
def register(request):
    # لو المستخدم داس زر التسجيل
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        # لو البيانات صاح
        if form.is_valid():
            user = form.save()  # إنشاء المستخدم
            Account.objects.create(user=user)  # إنشاء حساب بنكي ليهو
            login(request, user)  # دخولو طوالي
            return redirect('dashboard')  # تحويلو لصفحتو
    else:
        # لو لسه فاتح الصفحة، اعرض فورم فاضي
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


from .forms import LoginForm
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')  # غيّر dashboard لاسم صفحة الرئيسية حقتك
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})

# الصفحة الرئيسية، لازم تسجيل دخول أول
@login_required
def dashboard(request):
    # جيب حساب المستخدم الحالي
    account = Account.objects.get(user=request.user)
    # اعرضو في الصفحة
    return render(request, 'accounts/dashboard.html', {'account': account})


from django.contrib import messages
from django.db import transaction as db_transaction
from decimal import Decimal, InvalidOperation
from .models import Transaction

# صفحة تحويل القروش - خطوتين: فحص ثم تأكيد
@login_required
def transfer(request):
    sender_account = Account.objects.get(user=request.user)

    if request.method == 'POST':
        account_number = request.POST.get('account_number')
        amount_text = request.POST.get('amount')

        try:
            amount = Decimal(amount_text)
        except:
            messages.error(request, 'المبلغ ما صاح')
            return redirect('transfer')

        if amount <= 0:
            messages.error(request, 'المبلغ لازم يكون أكبر من صفر')
            return redirect('transfer')

        if amount > sender_account.balance:
            messages.error(request, 'رصيدك ما كفاية')
            return redirect('transfer')

        try:
            receiver_account = Account.objects.get(account_number=account_number)
        except Account.DoesNotExist:
            messages.error(request, 'رقم الحساب ما موجود')
            return redirect('transfer')

        if receiver_account == sender_account:
            messages.error(request, 'ما تقدر تحول لنفسك')
            return redirect('transfer')

        # الخطوة الثانية: لو جاي من صفحة التأكيد، نفذ التحويل
        if request.POST.get('confirm') == 'yes':
            # التأكد من الرقم السري
            if not sender_account.pin:
                messages.error(request, 'اعمل رقم سري أول قبل التحويل')
                return redirect('set_pin')

            if request.POST.get('pin') != sender_account.pin:
                messages.error(request, 'الرقم السري غلط')
                return redirect('transfer')

            # تنفيذ التحويل
            with db_transaction.atomic():
                sender_account.balance -= amount
                receiver_account.balance += amount
                sender_account.save()
                receiver_account.save()

            # سجلنا التحويلة في متغير عشان نوديك لإيصالها
            new_trans = Transaction.objects.create(
                sender=sender_account,
                receiver=receiver_account,
                amount=amount
            )

            messages.success(request, 'تم التحويل بنجاح')
            return redirect('receipt', pk=new_trans.id)

        # الخطوة الأولى: اعرض صفحة التأكيد قبل الخصم
        return render(request, 'accounts/confirm_transfer.html', {
            'receiver': receiver_account,
            'amount': amount,
            'account_number': account_number,
        })

    return render(request, 'accounts/transfer.html')


from django.db.models import Q
# صفحة كشف الحساب
@login_required
def history(request):
    # حساب المستخدم الحالي
    account = Account.objects.get(user=request.user)

    # جيب التحويلات الطلعت منو أو جاتو، الأحدث أول
    transactions = Transaction.objects.filter(
        Q(sender=account) | Q(receiver=account)
    ).order_by('-created_at')

    # ارسلها للصفحة مع حسابو
    return render(request, 'accounts/history.html', {
        'account': account,
        'transactions': transactions,
    })

from .models import ServicePayment

# صفحة شحن الرصيد والكهرباء
@login_required
def services(request):
    # حساب المستخدم الحالي
    account = Account.objects.get(user=request.user)

    if request.method == 'POST':
        service = request.POST.get('service')  # نوع الخدمة
        number = request.POST.get('number')  # رقم التلفون أو العداد

        try:
            amount = Decimal(request.POST.get('amount'))
        except:
            messages.error(request, 'المبلغ ما صاح')
            return redirect('services')

        # منع المبلغ الغلط
        if amount <= 0:
            messages.error(request, 'المبلغ لازم يكون أكبر من صفر')
            return redirect('services')

        # التأكد من كفاية الرصيد
        if amount > account.balance:
            messages.error(request, 'رصيدك ما كفاية')
            return redirect('services')

        # خصم المبلغ وتسجيل العملية
        with db_transaction.atomic():
            account.balance -= amount
            account.save()
            ServicePayment.objects.create(
                account=account,
                service=service,
                number=number,
                amount=amount
            )

        messages.success(request, 'تم الدفع بنجاح')
        return redirect('dashboard')

    return render(request, 'accounts/services.html')


# صفحة انشاء / تغيير الرقم السري
@login_required
def set_pin(request):
    account = Account.objects.get(user=request.user)

    if request.method == 'POST':
        # الرقم السري الجديد
        pin = request.POST.get('pin')

        # لازم يكون 4 أرقام بالضبط
        if not pin or len(pin) != 4 or not pin.isdigit():
            messages.error(request, 'الرقم السري لازم يكون 4 أرقام')
            return redirect('set_pin')

        # حفظ الرقم السري
        account.pin = pin
        account.save()
        messages.success(request, 'تم حفظ الرقم السري')
        return redirect('dashboard')

    return render(request, 'accounts/set_pin.html')

# صفحة إيصال تحويلة واحدة
@login_required
def receipt(request, pk):
    account = Account.objects.get(user=request.user)

    # جيب التحويلة دي بس
    trans = Transaction.objects.get(pk=pk)

    # أمن: ما تخلي زول يشوف إيصال ما حقو
    if trans.sender != account and trans.receiver != account:
        messages.error(request, 'ما عندك صلاحية')
        return redirect('dashboard')

    return render(request, 'accounts/receipt.html', {
        't': trans,
        'account': account,
    })