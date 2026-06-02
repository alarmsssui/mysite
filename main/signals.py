from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Booking
from .notifications import send_booking_status_email

@receiver(post_save, sender=Booking)
def booking_status_changed(sender, instance, created, **kwargs):
    # Отправляем уведомление только при обновлении (не при создании)
    # и только если статус изменился (можно отследить через old, но упростим)
    if not created:
        send_booking_status_email(instance)