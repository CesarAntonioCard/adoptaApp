from django import forms
from .models import TipoMascota, PostMascota
from datetime import date

class TipoMascotaForm(forms.ModelForm):
    class Meta:
        model = TipoMascota
        fields = ['nombre', 'descripcion']

        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. Perro'
            }),
            'descripcion': forms.Textarea(attrs={
                'class':'form-control',
                'placeholder':'Ej. Mascotas caninas de todas las razas',
                'rows':3
            }) 
        }

        labels = {
            'nombre':'Nombre del tipo',
            'descripcion': 'Descripcion'
        }

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if not nombre or nombre.strip() == '':
            raise forms.ValidationError("El nombre no puede estar vacio")
        if TipoMascota.objects.filter(nombre__iexact=nombre.strip()).exists():
            raise forms.ValidationError("Este tipo de mascota ya existe")
        return nombre.strip()
    
    def clean(self):
        cleaned = super().clean()
        nombre = cleaned.get('nombre')
        descripcion = cleaned.get('descripcion')
        if nombre and descripcion and nombre.strip().lower() == descripcion.strip().lower():
            raise forms.ValidationError("El nombre y la descripcion no pueden ser iguales")
        return cleaned
    
# Se encarga de renderizar los campos de la publicacion y de aplicar validaciones, personalizadas antes de guardar.   
class PostMascotaForm(forms.ModelForm):
    class Meta:
        model = PostMascota
        fields = ['titulo', 'descripcion', 'fecha', 'foto']

        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Título del momento con su mascota'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Descripción del momento con su mascota o historia',
                'rows': 3
            }),
            'fecha': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'foto': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
        }

        labels = {
            'titulo': 'Título',
            'descripcion': 'Descripción',
            'fecha': 'Fecha',
            'foto': 'Foto'
        }

    # Validación personalizada para evitar títulos repetidos por mascota
    def clean_titulo(self):
        titulo = self.cleaned_data.get('titulo')
        if not titulo:
            return titulo
        mascota = self.initial.get('mascota_id')
        if mascota:
            if PostMascota.objects.filter(mascota_id=mascota, titulo__iexact=titulo).exists():
                raise forms.ValidationError("El titulo ya existe para esta mascota.")
        return titulo

    # Validación que exige una descripción mínima
    def clean_descripcion(self):
        descripcion = self.cleaned_data.get('descripcion')
        if descripcion and len(descripcion) < 20:
            raise forms.ValidationError("La descripción debe tener al menos 20 caracteres.")
        return descripcion

    # Validación que evita fechas futuras
    def clean_fecha(self):
        fecha = self.cleaned_data.get('fecha')
        if fecha and fecha > date.today():
            raise forms.ValidationError("La fecha no puede ser mayor a la fecha actual.")
        return fecha

    # Validación general que compara titulo y descripción
    def clean(self):
        cleaned = super().clean()
        titulo = cleaned.get('titulo')
        descripcion = cleaned.get('descripcion')
        if titulo and descripcion and titulo.strip().lower() in descripcion.strip().lower():
            raise forms.ValidationError("El titulo y la descripcion no pueden ser iguales.")
        return cleaned
