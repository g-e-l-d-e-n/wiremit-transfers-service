INSERT INTO customers (name, email) VALUES
 ('Tendai Moyo','tendai@example.com'),
 ('Rudo Chikwanha','rudo@example.com'),
 ('Farai Ncube','farai@example.com'),
 ('Chipo Dube','chipo@example.com');

INSERT INTO recipients (customer_id, name, account_number) VALUES
 (1,'Mary Moyo','1001'),
 (1,'Joseph Moyo','1002'),
 (2,'Blessing Chikwanha','2001'),
 (3,'Nomsa Ncube','3001'),
 (2,'Tafara Mutasa','2002');

INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
 (1,1, 10.00, 2.00,   12.00,'PAID',     now() - interval '3 days'),
 (1,1,100.00, 3.00,  103.00,'PAID',     now() - interval '2 days'),
 (1,2,250.00, 7.50,  257.50,'PENDING',  now() - interval '5 hours'),
 (1,2, 50.00, 2.00,   52.00,'CANCELLED',now() - interval '1 day'),
 (2,3,1000.00,30.00,1030.00,'PAID',     now() - interval '6 days'),
 (2,3, 75.00, 2.25,   77.25,'FAILED',   now() - interval '4 days'),
 (2,5,400.00,12.00,  412.00,'PENDING',  now() - interval '20 minutes'),
 (3,4,600.00,18.00,  618.00,'PENDING',  now() - interval '2 hours'),
 (3,4,150.00, 4.50,  154.50,'PAID',     now() - interval '45 days'),
 (3,4, 20.00, 2.00,   22.00,'PAID',     now() - interval '1 day'),
 (2,5, 35.00, 2.00,   37.00,'PAID',     now() - interval '40 days');