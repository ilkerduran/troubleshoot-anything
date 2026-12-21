-- TEMPLATE | <database> | Rows per status and day in a time window (how big, since when)
--   Engine : SQL Server
--   Type   : READ
--   Input  : @From, @To = window in UTC (To exclusive); replace every <...> before running
--   Source : own (format example of the troubleshoot-anything kit)
--   Changed: -
--   Status : untested

-- INPUT ---------------------------------------------------
DECLARE @From datetime = '<yyyy-mm-dd>';   -- UTC
DECLARE @To   datetime = '<yyyy-mm-dd>';   -- UTC, exclusive
-- ---------------------------------------------------------

SELECT CAST(t.<created_column> AS date) AS [Day],
       t.<status_column>                AS [Status],
       COUNT(*)                         AS [Rows]
FROM   <schema>.<table> t WITH (NOLOCK)
WHERE  t.<created_column> >= @From
  AND  t.<created_column> <  @To
GROUP BY CAST(t.<created_column> AS date), t.<status_column>
ORDER BY [Day], [Status];
