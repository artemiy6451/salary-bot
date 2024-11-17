create table reports(
    id integer primary key autoincrement, 
    user_id integer not null,
    date datetime not null,
    money_from_day integer not null,
    money_in_cash integer not null,
    money_in_bank integer not null,
    all_money integer not null,
    percent integer not null
);
