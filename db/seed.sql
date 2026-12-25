-- Sample tickets. Everything here is invented for the project: the people, the
-- numbers and the ids are fake. Two of the rows contain personal data on
-- purpose, so the guardrail has something to catch.
--   psql "$DATABASE_URL" -f db/seed.sql

INSERT INTO tickets (ticket_id, subject, description, requester, department, category, status, priority, assignee, created_at)
VALUES
    ('T-1042', 'Laptop will not boot',
     'Pressed the power button this morning and the screen stays black, one long beep then nothing. Tried the charger from the desk next to mine. I am on 90000 12345 if you need me.',
     'Priya Nair', 'Finance', 'IT', 'open', 'P2', NULL, now() - interval '6 hours'),

    ('T-1043', 'VPN drops every ten minutes',
     'The VPN disconnects roughly every ten minutes and I have to sign in again each time. Started after the client update on Monday. Working from home, so I cannot use the office network.',
     'Arjun Rao', 'Engineering', 'IT', 'in_progress', 'P2', 'service-desk-2', now() - interval '2 days'),

    ('T-1044', 'Casual leave balance shows 7 days instead of 9',
     'The HR portal shows 7 casual leave days left for me but I have taken only 3 this year. Employee id 4471. Please check before I apply for leave next week.',
     'Meera Iyer', 'Marketing', 'HR', 'open', 'P3', NULL, now() - interval '1 day'),

    ('T-1045', 'Replacement laptop, cracked screen',
     'Screen cracked after it slipped off the desk. It still works but the left third is unreadable. Asset tag NB-2291. Happy to use the spare until a replacement is approved.',
     'Rohit Sharma', 'Sales', 'IT', 'waiting_on_user', 'P3', 'asset-team', now() - interval '4 days'),

    ('T-1046', 'Access to the finance shared drive',
     'I have moved to the reporting team this month and need read access to the finance shared drive. My manager is copied on the request. Contact: rohit.sharma@northbridge.example',
     'Rohit Sharma', 'Finance', 'Access', 'resolved', 'P3', 'service-desk-1', now() - interval '9 days'),

    ('T-1047', 'Payslip for November not visible',
     'The November payslip is missing from the HR portal, October is there. Bank statement shows the salary was paid, so this is only the document.',
     'Meera Iyer', 'Marketing', 'HR', 'closed', 'P4', 'payroll', now() - interval '20 days')
ON CONFLICT (ticket_id) DO NOTHING;
