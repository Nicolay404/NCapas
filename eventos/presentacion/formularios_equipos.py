from django import forms


def _entrada(tipo=forms.TextInput, **kwargs):
    attrs = {'class': 'form-control', **kwargs.pop('attrs', {})}
    return tipo(attrs=attrs, **kwargs)


class EquipoForm(forms.Form):
    nombre = forms.CharField(label='Nombre del equipo o club', max_length=100, widget=_entrada())
    deporte = forms.TypedChoiceField(label='Deporte', coerce=int, widget=_entrada(forms.Select))
    ciudad = forms.CharField(label='Ciudad', max_length=100, widget=_entrada())
    entrenador = forms.CharField(label='Entrenador', max_length=150, required=False, widget=_entrada())
    fecha_fundacion = forms.DateField(
        label='Fecha de fundación', required=False,
        widget=_entrada(forms.DateInput, attrs={'type': 'date'}, format='%Y-%m-%d'),
    )
    sede = forms.TypedChoiceField(
        label='Sede', coerce=int, required=False, empty_value=None, widget=_entrada(forms.Select),
    )
    integrantes = forms.TypedMultipleChoiceField(
        label='Integrantes', coerce=int, required=False, widget=_entrada(forms.SelectMultiple, attrs={'size': 8}),
    )

    def __init__(self, *args, deportes=(), sedes=(), participantes=(), **kwargs):
        super().__init__(*args, **kwargs)
        vacio = [('', '---------')]
        self.fields['deporte'].choices = vacio + [(d.pk, d.nombre) for d in deportes]
        self.fields['sede'].choices = vacio + [(s.pk, f'{s.nombre} ({s.ciudad})') for s in sedes]
        self.fields['integrantes'].choices = [(p.pk, p.nombre_completo) for p in participantes]
