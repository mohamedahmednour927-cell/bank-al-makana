from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']
        labels = {
            'username': 'اسم المستخدم:',
            'password1': 'كلمة السر:',
            'password2': 'تأكيد كلمة السر:',
        }
        help_texts = {
            'username': '',
            'password1': '',
            'password2': 'اكتب نفس كلمة السر مرة تانية للتأكيد.',
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'اسم المستخدم:'
        self.fields['password1'].label = 'كلمة السر:'
        self.fields['password2'].label = 'تأكيد كلمة السر:'
        self.fields['password2'].help_text = 'اكتب نفس كلمة السر مرة تانية للتأكيد.'

        # دي الشروط التحت الباسورد - قلبناها عربي
        self.fields['password1'].help_text = """
        <ul>
            <li>كلمة السر ما تكون شبه اسم المستخدم</li>
            <li>لازم تكون 8 حروف على الأقل</li>
            <li>ما تكون كلمة سر مشهورة وساهلة</li>
            <li>ما تكون أرقام بس</li>
        </ul>
        """


from django.contrib.auth.forms import AuthenticationForm

class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'اسم المستخدم:'
        self.fields['password'].label = 'كلمة السر:'
        self.fields['username'].widget.attrs.update({'placeholder': 'اكتب اسم المستخدم'})
        self.fields['password'].widget.attrs.update({'placeholder': 'اكتب كلمة السر'})