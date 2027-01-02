"""درخت دسته بندی ها و پیدا کردن کالاهای نزدیک به هم"""
from .models import Category, Product


class CategoryNode:
    def __init__(self, category, children, product_ids):
        self.category = category
        self.children = children
        self.product_ids = product_ids
        self.cover = None

    @property
    def total(self):
        return len(self.product_ids)


def category_tree():
    """دسته هایی که خودشان یا زیردسته هایشان کالا دارند"""
    children, products = {}, {}
    for category in Category.objects.all():
        children.setdefault(category.sub_category_id, []).append(category)
    for category_id, product_id in Product.category.through.objects.values_list('category_id', 'product_id'):
        products.setdefault(category_id, set()).add(product_id)

    def build(parent_id):
        nodes = []
        for category in children.get(parent_id, ()):
            branch = build(category.pk)
            # کالایی که در دو زیردسته است فقط یک بار شمرده می شود
            ids = products.get(category.pk, set()).union(*(node.product_ids for node in branch))
            if ids:
                nodes.append(CategoryNode(category, branch, ids))
        return nodes

    return build(None)


def add_covers(nodes):
    """عکس هر دسته: تصویر خودش، وگرنه عکس یکی از کالاهایش"""
    missing = set().union(*(node.product_ids for node in nodes if not node.category.image))
    photos = Product.objects.in_bulk(missing)
    for node in nodes:
        node.cover = node.category
        if not node.category.image:
            node.cover = max((photos[pk] for pk in node.product_ids),
                             key=lambda product: (product.is_available, product.pk))
    return nodes


def related_products(product, limit):
    """اول کالاهای همان دسته ها و اگر کم بود، بقیه کالاهای دسته های بالاتر"""
    categories = list(product.category.select_related('sub_category'))
    own = {category.pk for category in categories}
    wider = set().union(*(category.sub_category.family_ids() for category in categories if category.sub_category))
    found = []
    for ids in (own, wider):
        ids = Product.objects.filter(category__in=ids).exclude(pk__in=[product.pk, *(item.pk for item in found)])
        found += Product.objects.with_rating().filter(pk__in=ids.values('pk')).order_by(
            '-created', '-id')[:limit - len(found)]
    return found
