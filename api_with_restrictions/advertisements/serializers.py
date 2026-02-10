from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from advertisements.models import Advertisement, AdvertisementStatusChoices


class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя."""

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name')


class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления."""

    creator = UserSerializer(read_only=True)

    class Meta:
        model = Advertisement
        fields = (
            'id',
            'title',
            'description',
            'creator',
            'status',
            'created_at',
        )

    def create(self, validated_data):
        """Создание объявления"""
        validated_data["creator"] = self.context["request"].user
        return super().create(validated_data)

    def validate(self, data):
        request = self.context['request']
        user = request.user

        status = data.get('status')

        if status == AdvertisementStatusChoices.OPEN:
            open_ads_count = Advertisement.objects.filter(
                creator=user,
                status=AdvertisementStatusChoices.OPEN
            ).count()

            # Создание нового объявления
            if self.instance is None and open_ads_count >= 10:
                raise ValidationError(
                    'Нельзя иметь более 10 открытых объявлений'
                )

            # Обновление существующего (CLOSED → OPEN)
            if (
                self.instance
                and self.instance.status != AdvertisementStatusChoices.OPEN
                and open_ads_count >= 10
            ):
                raise ValidationError(
                    'Нельзя иметь более 10 открытых объявлений'
                )

        return data
