from rest_framework import serializers
from .models import Category, Transaction
from finance.accounts.serializers import AccountSerializer

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'type', 'icon', 'created_at')
        read_only_fields = ('id', 'created_at')

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class TransactionWriteSerializer(serializers.ModelSerializer):
    type = serializers.CharField(required=False)
    amount = serializers.DecimalField(max_digits=15, decimal_places=2, required=False)
    original_amount = serializers.DecimalField(max_digits=15, decimal_places=2, required=False)

    class Meta:
        model = Transaction
        fields = ('id', 'type', 'original_amount', 'original_currency', 'amount', 'date', 'account', 'category', 'description', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')

    def validate_original_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Tranzaksiya summasi noldan katta bo'lishi kerak.")
        return value

    def validate(self, attrs):
        request = self.context.get('request')
        user = request.user if request else None
        view = self.context.get('view')

        amount_val = attrs.get('amount')
        original_amount_val = attrs.get('original_amount')

        if original_amount_val is None:
            if amount_val is not None:
                attrs['original_amount'] = amount_val
            elif self.instance:
                attrs['original_amount'] = self.instance.original_amount
            else:
                raise serializers.ValidationError({"original_amount": "Tranzaksiya summasi ko'rsatilishi shart."})

        tx_type = attrs.get('type')
        if not tx_type:
            if not self.instance:
                view_class_name = view.__class__.__name__ if view else ''
                if view_class_name == 'IncomeTransactionViewSet':
                    tx_type = 'INCOME'
                elif view_class_name == 'ExpenseTransactionViewSet':
                    tx_type = 'EXPENSE'
                else:
                    raise serializers.ValidationError({"type": "Tranzaksiya turi (type) ko'rsatilishi shart."})
                attrs['type'] = tx_type
            else:
                tx_type = self.instance.type
        
        account = attrs.get('account', self.instance.account if self.instance else None)
        category = attrs.get('category', self.instance.category if self.instance else None)

        if account and user and account.user != user:
            raise serializers.ValidationError({
                "account": f"Sizga tegishli bo'lmagan hisobni ishlata olmaysiz. (ID: {account.id}, Nomi: '{account.name}')"
            })

        if category and user and category.user is not None and category.user != user:
            raise serializers.ValidationError({
                "category": f"Sizga tegishli bo'lmagan toifani ishlata olmaysiz. (ID: {category.id}, Nomi: '{category.name}')"
            })

        if category and tx_type and category.type != tx_type:
            raise serializers.ValidationError({
                "category": f"Kategoriya turi ({category.type}) tranzaksiya turiga ({tx_type}) mos kelishi kerak."
            })

        return attrs

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class TransactionReadSerializer(serializers.ModelSerializer):
    account = AccountSerializer(read_only=True)
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Transaction
        fields = ('id', 'type', 'original_amount', 'original_currency', 'amount', 'date', 'account', 'category', 'description', 'created_at', 'updated_at')
        read_only_fields = fields
