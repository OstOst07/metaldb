from pathlib import Path

content = '''<!DOCTYPE html>
<html>
<head>
    <title>Manage Members</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        :root {
            color-scheme: dark;
            font-family: Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }

        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            min-height: 100vh;
            background: radial-gradient(circle at top left, rgba(145, 58, 185, 0.16), transparent 18%),
                        radial-gradient(circle at bottom right, rgba(64, 15, 96, 0.18), transparent 20%),
                        linear-gradient(180deg, #050106 0%, #09020f 100%);
            color: #f3ebff;
        }

        .page {
            width: min(1160px, calc(100% - 32px));
            margin: 0 auto;
            padding: 32px 0 48px;
        }

        .header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            flex-wrap: wrap;
            gap: 18px;
            margin-bottom: 32px;
        }

        .header h1 {
            margin: 0;
            font-size: clamp(2rem, 2.6vw, 2.8rem);
            letter-spacing: -0.04em;
        }

        .header p {
            margin: 10px 0 0;
            color: #b8adf2;
        }

        .card {
            background: rgba(14, 10, 24, 0.96);
            border: 1px solid rgba(167, 76, 218, 0.18);
            border-radius: 28px;
            box-shadow: 0 28px 80px rgba(41, 9, 84, 0.22);
            padding: 30px;
        }

        .form-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(200px, 1fr));
            gap: 18px;
            align-items: end;
        }

        label {
            display: block;
            margin-bottom: 10px;
            color: #d7c9f7;
            font-weight: 700;
        }

        select,
        input {
            width: 100%;
            padding: 14px 16px;
            border-radius: 16px;
            border: 1px solid rgba(179, 111, 243, 0.18);
            background: rgba(14, 12, 24, 0.92);
            color: #f8f3ff;
            font-size: 0.98rem;
        }

        button {
            border: none;
            border-radius: 999px;
            padding: 14px 22px;
            background: #9d4edd;
            color: white;
            font-weight: 700;
            cursor: pointer;
            transition: transform 0.18s ease, background 0.18s ease;
        }

        button:hover {
            transform: translateY(-1px);
            background: #7c3aed;
        }

        .table-wrap {
            overflow-x: auto;
            margin-top: 32px;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            min-width: 640px;
        }

        th,
        td {
            padding: 16px 18px;
            text-align: left;
        }

        thead {
            border-bottom: 1px solid rgba(170, 107, 232, 0.18);
        }

        th {
            color: #c5b8f6;
            font-weight: 700;
        }

        tbody tr {
            border-bottom: 1px solid rgba(151, 113, 233, 0.12);
        }

        td {
            color: #e9e0ff;
        }

        .empty-state {
            padding: 24px;
            text-align: center;
            color: #a59ed4;
        }

        .back-link {
            color: #9d4edd;
            text-decoration: none;
            font-weight: 700;
        }

        @media (max-width: 820px) {
            .form-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="page">
        <div class="header">
            <div>
                <h1>Members & Crew</h1>
                <p>Admin-only management for band members and crew links.</p>
            </div>
            <a class="back-link" href="/">← Back home</a>
        </div>

        <section class="card">
            <form method="post">
                {% csrf_token %}
                <div class="form-grid">
                    <div>
                        <label for="band_id">Band</label>
                        <select id="band_id" name="band_id">
                            {% for band in bands %}
                                <option value="{{ band.id }}">{{ band.name }}</option>
                            {% endfor %}
                        </select>
                    </div>

                    <div>
                        <label for="person_id">Person</label>
                        <select id="person_id" name="person_id">
                            {% for person in people %}
                                <option value="{{ person.id }}">{{ person.name }}</option>
                            {% endfor %}
                        </select>
                    </div>

                    <div>
                        <label for="role">Role</label>
                        <input id="role" type="text" name="role" placeholder="Guitarist, Vocalist...">
                    </div>

                    <div>
                        <button type="submit">Add Member</button>
                    </div>
                </div>
            </form>

            <div class="table-wrap">
                <table>
                    <thead>
                        <tr>
                            <th>Band</th>
                            <th>Person</th>
                            <th>Role</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for link in links %}
                        <tr>
                            <td>{{ link.band.name }}</td>
                            <td>{{ link.person.name }}</td>
                            <td>{{ link.role }}</td>
                        </tr>
                        {% empty %}
                        <tr>
                            <td colspan="3" class="empty-state">Ingen medlemmer funnet. Legg til en ny person for å begynne.</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </section>
    </div>
</body>
</html>
''', encoding='utf-8')
Path('music/templates/admin_cast_crew.html').write_text(content, encoding='utf-8')
