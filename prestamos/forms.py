from django import forms
from datetime import datetime, timedelta, date
from admins.models import Lector, Bibliotecario
from libros.models import Libro


class NewPrestamoForm(forms.Form):
    fechaPrestamo = forms.DateField(
        label='Fecha de Préstamo',
        widget=forms.DateInput(attrs={'type': 'date'}),
        initial=datetime.now().date()
    )
    fechaDevolucion = forms.DateField(
        label='Fecha de devolución',
        widget=forms.DateInput(attrs={'type': 'date'}),
        initial=(datetime.now() + timedelta(days=1)).date(),
    )

    estadoLibro = forms.ChoiceField(
        choices=[('bueno', 'Bueno'), ('regular', 'Regular'), ('malo', 'Malo')],
        label='Estado del libro',
        initial='regular',
        widget=forms.RadioSelect,
    )

    lector = forms.ChoiceField(
        choices=[('', 'Elija una opción')] + [(l.id, l.persona) for l in Lector.objects.all()],
        widget=forms.Select,
        required=False,
    )

    libro = forms.ChoiceField(
        choices=[('', 'Elija una opción')] + [(lib.id, lib.titulo) for lib in Libro.objects.all()],
        widget=forms.Select,
        required=False,
    )

    def validate_date(self, fecha: date, field_name: str):
        feriados = [
            date(2025, 1, 1),   # Año Nuevo
            date(2025, 5, 1),   # Día del Trabajador
            date(2025, 12, 25), # Navidad
        ]
        date_name = 'fecha prestamo' if field_name == 'fechaPrestamo' else 'fecha devolución'
        if fecha.weekday() in (5, 6):  # sábado o domingo
            self.add_error(field_name, f"La {date_name} no puede ser en fin de semana")

        if fecha in feriados:
            self.add_error(field_name, f"La {date_name} no puede ser en un feriado")

        return fecha

    def clean_fechaPrestamo(self):
        fechaPrestamo = self.cleaned_data['fechaPrestamo']
        if fechaPrestamo < datetime.now().date():
            self.add_error('fechaPrestamo', "La fecha de préstamo no puede ser en el pasado")

        self.validate_date(fechaPrestamo, 'fechaPrestamo')
        return fechaPrestamo

    def clean_fechaDevolucion(self):
        fechaPrestamo = self.cleaned_data.get('fechaPrestamo')
        fechaDevolucion = self.cleaned_data['fechaDevolucion']

        self.validate_date(fechaDevolucion, 'fechaDevolucion')

        if fechaPrestamo and fechaDevolucion <= fechaPrestamo:
            self.add_error('fechaDevolucion', "La fecha de devolución debe ser posterior a la fecha de préstamo")

        return fechaDevolucion

    def clean_lector(self):
        lector = self.cleaned_data['lector']
        if lector == '':
            self.add_error('lector', "Debe seleccionar un lector")
        return int(lector)  # convertir a entero para usar en el modelo

    def clean_libro(self):
        libro = self.cleaned_data['libro']
        if libro == '':
            self.add_error('libro', "Debe seleccionar un libro")
        return int(libro)  # convertir a entero para usar en el modelo
