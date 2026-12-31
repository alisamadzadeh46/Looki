(function ($) {
    'use strict';

    var toastTimer;

    function faNum(value) {
        return String(value).replace(/\d/g, function (digit) {
            return '۰۱۲۳۴۵۶۷۸۹'[digit];
        });
    }

    function toman(value) {
        return faNum(Number(value).toLocaleString('en-US')) + ' تومان';
    }

    function toast(message, ok) {
        clearTimeout(toastTimer);
        $('#toast').text(message).toggleClass('error', !ok).addClass('show');
        toastTimer = setTimeout(function () {
            $('#toast').removeClass('show');
        }, 3500);
    }

    function send(form, done) {
        var $form = $(form);
        if ($form.data('busy')) return;
        $form.data('busy', true);
        $.ajax({url: form.action, type: 'POST', data: $form.serialize()})
            .done(function (data) {
                if (data.login_url) {
                    window.location.href = data.login_url;
                    return;
                }
                toast(data.message, data.ok);
                done(data);
            })
            .fail(function () {
                toast('ارتباط با سایت برقرار نشد. دوباره تلاش کنید', false);
            })
            .always(function () {
                $form.data('busy', false);
            });
    }

    function refreshCart(data) {
        $('.js-count-cart').text(faNum(data.count));
        $('.js-mini-cart').html(data.mini_cart);
    }

    // سبد خرید
    $(document).on('submit', '.js-add-to-cart, .js-cart-remove', function (e) {
        // در صفحه سبد خرید جدول هم باید تازه شود
        if ($(this).hasClass('js-cart-remove') && $('.js-cart-quantity').length) return;
        e.preventDefault();
        send(this, refreshCart);
    });

    $(document).on('click', '.count .increment, .count .decrement', function () {
        var input = $(this).closest('.count').find('input')[0];
        var step = $(this).hasClass('increment') ? 1 : -1;
        var value = Math.min(Math.max((parseInt(input.value, 10) || 1) + step, Number(input.min)), Number(input.max));
        if (value !== parseInt(input.value, 10)) $(input).val(value).trigger('change');
    });

    $(document).on('change', '.js-cart-quantity input', function () {
        this.form.submit();
    });

    // علاقه مندی و مقایسه
    $(document).on('submit', '.js-toggle', function (e) {
        e.preventDefault();
        var url = this.action;
        send(this, function (data) {
            $('.js-count-' + data.kind).text(faNum(data.count));
            $('.js-toggle').filter(function () {
                return this.action === url;
            }).find('button').toggleClass('active', data.active);
        });
    });

    // مشاهده سریع
    $(document).on('click', '.js-quick-view', function (e) {
        e.preventDefault();
        var link = this;
        $.get($(link).data('url'))
            .done(function (html) {
                $('#quick-view .modal-body').html(html);
                $('#quick-view').modal('show');
            })
            .fail(function () {
                window.location.href = link.href;
            });
    });

    $(document).on('submit', '.js-confirm', function () {
        return window.confirm($(this).data('confirm'));
    });

    $('.js-reviews').on('click', function () {
        $('#tab-reviews').tab('show');
    });

    // فیلترهای فروشگاه
    $('#sort').on('change', function () {
        this.form.submit();
    });

    var $slider = $('#price-slider');
    if ($slider.length) {
        var low = Number($slider.data('low')), high = Number($slider.data('high'));
        var $min = $('input[name=min_price]'), $max = $('input[name=max_price]');
        var showPrices = function (values) {
            $('#price-label').text('از ' + toman(values[0]) + ' تا ' + toman(values[1]));
        };
        var values = [Number($min.val() || low), Number($max.val() || high)];
        $slider.slider({
            range: true, min: low, max: high, values: values,
            slide: function (event, ui) {
                showPrices(ui.values);
            },
            change: function (event, ui) {
                $min.val(ui.values[0] > low ? ui.values[0] : '');
                $max.val(ui.values[1] < high ? ui.values[1] : '');
            }
        });
        showPrices(values);
    }
})(jQuery);
