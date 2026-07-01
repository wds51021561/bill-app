import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm'

@Entity()
export class Asset {
    @PrimaryGeneratedColumn()
    id: number

    @Column({ type: 'text' })
    name: string

    @Column({ type: 'text' })
    category: string

    @Column({ type: 'real' })
    price: number

    @Column({ type: 'text' })
    status: string

    @Column({ type: 'datetime', default: () => 'CURRENT_TIMESTAMP' })
    created_at: Date
}
