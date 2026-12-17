from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import CustomUser


@receiver(post_save, sender=CustomUser)
def ensure_user_profile(sender, instance, created, **kwargs):
    """Automatically create a UserProfile whenever a new user registers."""
    if created:
        from apps.profiles.models import UserProfile

        UserProfile.objects.get_or_create(
            user=instance,
            defaults={"full_name": instance.full_name},
        )
