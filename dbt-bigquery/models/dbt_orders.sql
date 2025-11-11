SELECT
  CAST(orders.order_id AS VARCHAR) AS order_id,
  orders.order_date,
  CAST(orders.partner_id AS VARCHAR) AS partner_id,
  partners.partner_name,
  partners.partner_commission,
  orders.currency,
  orders.basket_total,
  orders.profit,
  orders.referrer,
  CAST(orders.user_id AS VARCHAR) AS user_id,
  users.email,
  users.created_date AS user_created_date,
  users.browser,
  JSON_EXTRACT_PATH_TEXT(shipping_address, 'city') AS shipping_city,
  JSON_EXTRACT_PATH_TEXT(shipping_address, 'country') AS shipping_country
FROM {{ ref('orders') }} AS orders
LEFT JOIN {{ ref('users') }} AS users
  ON CAST(orders.user_id AS VARCHAR) = CAST(users.user_id AS VARCHAR)
LEFT JOIN {{ ref('partners') }} AS partners
  ON CAST(orders.partner_id AS VARCHAR) = CAST(partners.partner_id AS VARCHAR)