# Plan Arquitectónico (HU-12)
- Módulos a intervenir: `src/reservas/entidades.py`, `src/reservas/puertos.py` y `src/reservas/servicios.py`.
- Reutilizar: `Cita.verificar_anticipacion()`, `Horario.ocupar()/liberar()` y `ServicioNotificaciones`.
- Qué NO hacer: No liberar el horario origen antes de validar el horario destino ni agregar dependencias externas.
