from rest_framework import serializers
from .models import Account, Transfer

class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ('id', 'name', 'balance', 'currency', 'account_type', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class TransferSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transfer
        fields = ('id', 'from_account', 'to_account', 'amount', 'date', 'description', 'created_at')
        read_only_fields = ('id', 'created_at')

    def validate(self, attrs):
        request = self.context.get('request')
        user = request.user if request else None
        
        from_account = attrs.get('from_account')
        to_account = attrs.get('to_account')
        amount = attrs.get('amount')

        if from_account and user and from_account.user != user:
            raise serializers.ValidationError({
                "from_account": f"Sizga tegishli bo'lmagan hisobdan pul o'tkaza olmaysiz. (ID: {from_account.id}, Nomi: '{from_account.name}')"
            })
        if to_account and user and to_account.user != user:
            raise serializers.ValidationError({
                "to_account": f"Sizga tegishli bo'lmagan hisobga pul o'tkaza olmaysiz. (ID: {to_account.id}, Nomi: '{to_account.name}')"
            })
        if from_account == to_account:
            raise serializers.ValidationError({"to_account": "Pulni o'z hisobingizdan o'z hisobingizga o'tkaza olmaysiz."})
        if amount <= 0:
            raise serializers.ValidationError({"amount": "O'tkazma summasi noldan katta bo'lishi kerak."})
        if from_account and from_account.balance < amount:
            raise serializers.ValidationError({"amount": "Hisobingizda mablag' yetarli emas."})
            
        return attrs

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)
