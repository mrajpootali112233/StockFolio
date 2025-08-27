# Vercel Deployment Guide for MyGrowVest

This guide will help you deploy the MyGrowVest Flask application on Vercel.

## Prerequisites

1. **Vercel Account**: Sign up at [vercel.com](https://vercel.com)
2. **GitHub/GitLab/Bitbucket Account**: For source code hosting
3. **PostgreSQL Database**: Set up on a service like Supabase, Neon, or Railway
4. **Vercel CLI** (optional): `npm i -g vercel`

## Step 1: Prepare Your Repository

1. **Push your code to GitHub/GitLab/Bitbucket**
   ```bash
   git add .
   git commit -m "Initial commit for Vercel deployment"
   git push origin main
   ```

2. **Ensure all Vercel configuration files are present**:
   - `vercel.json` ✅
   - `runtime.txt` ✅
   - `wsgi.py` ✅
   - `.vercelignore` ✅
   - `requirements.txt` ✅

## Step 2: Set Up PostgreSQL Database

1. **Create a PostgreSQL database** on one of these services:
   - [Supabase](https://supabase.com) (Recommended)
   - [Neon](https://neon.tech)
   - [Railway](https://railway.app)
   - [Render](https://render.com)

2. **Get your database connection string**:
   ```
   postgresql://username:password@host:port/database
   ```

## Step 3: Deploy on Vercel

### Option A: Deploy via Vercel Dashboard (Recommended)

1. **Go to [vercel.com](https://vercel.com)** and sign in
2. **Click "New Project"**
3. **Import your Git repository**
4. **Configure the project**:
   - **Framework Preset**: Other
   - **Root Directory**: `./` (leave empty)
   - **Build Command**: Leave empty (Vercel will auto-detect)
   - **Output Directory**: Leave empty
   - **Install Command**: `pip install -r requirements.txt`

5. **Add Environment Variables**:
   ```
   SECRET_KEY=your-super-secret-key-here
   DATABASE_URL=postgresql://username:password@host:port/database
   ADMIN_USERNAME=admin
   ADMIN_EMAIL=admin@mygrowvest.com
   ADMIN_PASSWORD=your-secure-admin-password
   FLASK_ENV=production
   ```

6. **Click "Deploy"**

### Option B: Deploy via Vercel CLI

1. **Install Vercel CLI**:
   ```bash
   npm i -g vercel
   ```

2. **Login to Vercel**:
   ```bash
   vercel login
   ```

3. **Deploy**:
   ```bash
   vercel
   ```

4. **Follow the prompts** and add environment variables when asked

## Step 4: Configure Environment Variables

After deployment, go to your Vercel project dashboard and add these environment variables:

### Required Variables:
```
SECRET_KEY=your-super-secret-key-here
DATABASE_URL=postgresql://username:password@host:port/database
ADMIN_USERNAME=admin
ADMIN_EMAIL=admin@mygrowvest.com
ADMIN_PASSWORD=your-secure-admin-password
FLASK_ENV=production
```

### Optional Variables:
```
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAX_CONTENT_LENGTH=16777216
UPLOAD_FOLDER=uploads
BINANCE_ID=941704599
MIN_WITHDRAWAL=20
PLAN_LOCK_DAYS=30
REFERRAL_COMMISSION=0.05
```

## Step 5: Run Database Migrations

After deployment, you need to run database migrations:

1. **Access your Vercel function logs** to get the function URL
2. **Use Vercel CLI to run migrations**:
   ```bash
   vercel env pull .env.local
   flask db upgrade
   ```

3. **Or create an admin user via CLI**:
   ```bash
   vercel env pull .env.local
   flask create-admin
   ```

## Step 6: Test Your Deployment

1. **Visit your Vercel URL** (e.g., `https://mygrowvest.vercel.app`)
2. **Test the login page**
3. **Create an admin user** if needed
4. **Test all features**:
   - User registration
   - Deposit submission
   - Plan creation
   - Admin dashboard

## Important Notes for Vercel Deployment

### File Uploads
- Vercel has a **read-only filesystem** after deployment
- File uploads will **not persist** between requests
- Consider using **cloud storage** (AWS S3, Cloudinary) for file uploads

### Database Migrations
- Run migrations **after deployment**
- Use Vercel CLI or create a migration endpoint

### Environment Variables
- **Never commit sensitive data** to your repository
- Use Vercel's environment variable system
- Update variables through the Vercel dashboard

### Limitations
- **Serverless functions** have execution time limits
- **No persistent file storage**
- **Cold starts** may affect performance

## Troubleshooting

### Common Issues:

1. **Build Fails**:
   - Check `requirements.txt` for compatibility
   - Ensure all dependencies are listed
   - Check Python version in `runtime.txt`

2. **Database Connection Issues**:
   - Verify `DATABASE_URL` format
   - Check database credentials
   - Ensure database is accessible from Vercel

3. **Import Errors**:
   - Check file paths in `vercel.json`
   - Ensure all files are included (not in `.vercelignore`)

4. **Environment Variables Not Working**:
   - Redeploy after adding variables
   - Check variable names (case-sensitive)
   - Restart the function

### Getting Help:

1. **Check Vercel Function Logs**:
   - Go to your project dashboard
   - Click on "Functions" tab
   - View logs for errors

2. **Vercel Documentation**:
   - [Python on Vercel](https://vercel.com/docs/functions/serverless-functions/runtimes/python)
   - [Environment Variables](https://vercel.com/docs/projects/environment-variables)

## Production Considerations

1. **Use a Production Database**:
   - Supabase, Neon, or Railway for PostgreSQL
   - Avoid SQLite for production

2. **Set Up Monitoring**:
   - Vercel Analytics
   - Error tracking (Sentry)
   - Performance monitoring

3. **Security**:
   - Use strong `SECRET_KEY`
   - Enable HTTPS (automatic on Vercel)
   - Regular security updates

4. **Backup Strategy**:
   - Regular database backups
   - Code version control
   - Environment variable backups

## Support

If you encounter issues:

1. Check the [Vercel documentation](https://vercel.com/docs)
2. Review the [MyGrowVest README.md](README.md)
3. Check function logs in your Vercel dashboard
4. Ensure all environment variables are set correctly

---

**Happy Deploying! 🚀**
