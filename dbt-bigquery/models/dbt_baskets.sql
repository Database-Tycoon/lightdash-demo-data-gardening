SELECT
  CAST(basket.order_id AS VARCHAR) AS order_id,
  CAST(basket.basket_item_id AS VARCHAR) AS item_id,
  basket.ordered_product_skus AS sku,
  product.product_name,
  product.price_currency AS currency,
  basket.price_amount AS item_price,
  basket.basket_total,
  orders.order_date,
  orders.profit,
  (
    basket.price_amount * partners.partner_commission
  ) AS item_profit,
  orders.partner_id,
  partners.partner_name,
  partners.partner_commission
FROM {{ ref('baskets') }} AS basket
LEFT JOIN {{ ref('products') }} AS product
  ON CAST(ordered_product_skus AS VARCHAR) = CAST(product.sku AS VARCHAR)
LEFT JOIN {{ ref('orders') }} AS orders
  ON CAST(basket.order_id AS VARCHAR) = CAST(orders.order_id AS VARCHAR)
LEFT JOIN {{ ref('partners') }} AS partners
  ON CAST(orders.partner_id AS VARCHAR) = CAST(partners.partner_id AS VARCHAR)