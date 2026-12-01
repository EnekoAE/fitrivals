from django import forms
from .models import Usuario, Entrenamiento, Circulo
from django.contrib.auth.password_validation import validate_password


class RegistroUsuarioForm(forms.ModelForm):
    password = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Crea una contraseña',
            'required': True,
        })
    )

    class Meta:
        model = Usuario
        fields = ['nombre', 'email', 'password']
        labels = {
            'nombre': 'Nombre de usuario',
            'email': 'Correo electrónico',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={
                'placeholder': 'Ej. jonzaldivar',
                'required': True,
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'tuemail@ejemplo.com',
                'required': True,
            }),
        }

    def clean_password(self):
        password = self.cleaned_data.get('password')
        usuario_temporal = Usuario(
            nombre=self.cleaned_data.get('nombre', ''),
            email=self.cleaned_data.get('email', ''),
        )
        validate_password(password, user=usuario_temporal)
        return password


class LoginUsuarioForm(forms.Form):
    nombre = forms.CharField(
        label='Nombre de usuario',
        widget=forms.TextInput(attrs={
            'placeholder': 'Introduce tu nombre de usuario',
            'required': True,
        })
    )
    password = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Introduce tu contraseña',
            'required': True,
        })
    )


class EntrenamientoForm(forms.ModelForm):
    class Meta:
        model = Entrenamiento
        fields = ['duracion_minutos', 'notas']
        labels = {
            'duracion_minutos': 'Duración (minutos)',
            'notas': 'Notas de la sesión',
        }
        widgets = {
            'duracion_minutos': forms.NumberInput(attrs={'min': 1, 'placeholder': 'Ej: 45'}),
            'notas': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Sensaciones, rutina del día...'}),
        }


class CirculoForm(forms.ModelForm):
    invitados = forms.ModelMultipleChoiceField(
        queryset=Usuario.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label='Invitar atletas al crear (opcional)'
    )

    class Meta:
        model = Circulo
        fields = ['nombre', 'descripcion']
        labels = {
            'nombre': 'Nombre del círculo',
            'descripcion': 'Descripción',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Ej: Gimnasio Deusto, Liga Mañanas...'}),
            'descripcion': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Describe brevemente este círculo...'}),
        }

    def __init__(self, *args, usuario_actual=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['invitados'].label_from_instance = lambda obj: obj.nombre
        if usuario_actual:
            self.fields['invitados'].queryset = Usuario.objects.exclude(pk=usuario_actual.pk).order_by('nombre')