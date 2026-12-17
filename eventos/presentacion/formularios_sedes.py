from django import forms

TIPOS = [
    ('estadio', 'Estadio'), ('coliseo', 'Coliseo'), ('cancha', 'Cancha'),
    ('piscina', 'Piscina'), ('pista', 'Pista'), ('otro', 'Otro'),
]


def _entrada(tipo=forms.TextInput, **attrs):
    return tipo(attrs={'class': 'form-control', **attrs})


class SedeForm(forms.Form):
    nombre = forms.CharField(label='Nombre', max_length=150, widget=_entrada())
    tipo = forms.ChoiceField(label='Tipo', choices=[('', '---------')] + TIPOS, widget=_entrada(forms.Select))
    direccion = forms.CharField(label='Dirección', max_length=200, widget=_entrada())
    ciudad = forms.CharField(label='Ciudad', max_length=100, widget=_entrada())
    capacidad = forms.IntegerField(label='Capacidad', max_value=1000000, widget=_entrada(forms.NumberInput, min=1))
    deportes = forms.TypedMultipleChoiceField(
        label='Deportes que se pueden practicar', coerce=int, required=False,
        widget=_entrada(forms.SelectMultiple),
    )
    disponible = forms.BooleanField(
        label='Disponible', required=False, initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    def __init__(self, *args, deportes=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deportes'].choices = [(d.pk, d.nombre) for d in deportes]
