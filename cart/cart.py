from product.models import Product


class Cart:
    """سبد خرید در session؛ فقط شناسه و تعداد ذخیره می شود و قیمت همیشه از دیتابیس می آید"""
    SESSION_KEY = 'cart'

    def __init__(self, request):
        self.session = request.session
        self.data = self.session.get(self.SESSION_KEY, {})
        self._items = None

    def save(self):
        self.session[self.SESSION_KEY] = self.data
        self._items = None

    def set(self, product, quantity):
        """تعداد را تا سقف موجودی ثبت می کند و تعداد نهایی را برمی گرداند"""
        quantity = min(max(quantity, 0), product.max_quantity)
        if quantity:
            self.data[str(product.pk)] = quantity
        else:
            self.data.pop(str(product.pk), None)
        self.save()
        return quantity

    def add(self, product, quantity=1):
        return self.set(product, self.quantity_of(product) + quantity)

    def remove(self, product_id):
        self.data.pop(str(product_id), None)
        self.save()

    def clear(self):
        self.data = {}
        self.session.pop('coupon', None)
        self.save()

    def quantity_of(self, product):
        return self.data.get(str(product.pk), 0)

    @property
    def items(self):
        if self._items is None:
            products = Product.objects.in_bulk([int(pk) for pk in self.data])
            self._items = []
            for pk, quantity in self.data.items():
                product = products.get(int(pk))
                if product is None:
                    continue
                self._items.append({
                    'product': product,
                    'quantity': quantity,
                    'price': product.final_price,
                    'total': product.final_price * quantity,
                    'available': quantity <= product.max_quantity,
                })
        return self._items

    def __iter__(self):
        return iter(self.items)

    def __len__(self):
        return sum(item['quantity'] for item in self.items)

    @property
    def total(self):
        return sum(item['total'] for item in self.items if item['available'])

    @property
    def has_problem(self):
        return any(not item['available'] for item in self.items)
