SELECT
  CAST(user_id AS VARCHAR) AS user_id,
  email,
  created_date,
  browser,
  shipping_address
FROM {{ ref('users') }}