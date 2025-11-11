{{
  config(
    tags = ['lightdash']
  )
}}

SELECT
  CAST(requests.request_id AS VARCHAR) AS request_id,
  CAST(requests.order_id AS VARCHAR) AS order_id,
  requests.request_date,
  requests.reason,
  requests.feedback_rating,
  orders.order_date,
  orders.basket_total,
  orders.profit,
  orders.referrer,
  CAST(orders.partner_id AS VARCHAR) AS partner_id,
  partners.partner_name,
  partners.partner_commission,
  CAST(orders.user_id AS VARCHAR) AS user_id,
  users.email,
  users.created_date,
  users.browser
FROM {{ ref('support_requests') }} AS requests
LEFT JOIN {{ ref('orders') }} AS orders
  ON requests.order_id = orders.order_id
LEFT JOIN {{ ref('partners') }} AS partners
  ON orders.partner_id = partners.partner_id
LEFT JOIN {{ ref('users') }} AS users
  ON orders.user_id = users.user_id