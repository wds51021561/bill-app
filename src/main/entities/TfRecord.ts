import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm'

@Entity()
export class TfRecord {
    @PrimaryGeneratedColumn()
    id: number

    @Column({ type: 'integer' })
    workflow_id: number

    @Column({ type: 'text' })
    title: string

    @Column({ type: 'text', nullable: true })
    description: string

    @Column({ type: 'integer' })
    current_segment_id: number

    @Column({ type: 'integer', default: 0 })
    is_archived: number

    @Column({ type: 'datetime', default: () => 'CURRENT_TIMESTAMP' })
    created_at: Date

    @Column({ type: 'datetime', default: () => 'CURRENT_TIMESTAMP' })
    updated_at: Date
}
