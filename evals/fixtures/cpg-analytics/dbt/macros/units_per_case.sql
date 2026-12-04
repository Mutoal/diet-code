{% macro units_per_case(pack_code) %}
    case {{ pack_code }}
        when 'SINGLE' then 1
        when '6PK' then 6
        when 'TRAY12' then 12
        when 'CASE24' then 24
    end
{% endmacro %}
